/* Feed the EXP-0005 key schedule against emulated time instead of host time.
 *
 * Same schedule format and REPLAY_KEY log as research/experiments/EXP-0005/
 * sdl_replay.c. The clock is the length of the -soundrecord WAV, which grows
 * only as the emulator produces audio (48 kHz, 16-bit stereo: 192 bytes per
 * ms). Each event fires once the WAV holds its target of audio. Targets
 * accumulate GOLD_REPLAY_PACE ms per schedule ms, or GOLD_REPLAY_FF_PACE
 * while the schedule's fast-forward is on (each press of Tab, scancode 43,
 * toggles it, as -fftoggle 1 does in capture.sh), plus
 * GOLD_REPLAY_OFFSET_MS. Paces below 1 reproduce a control run in which the
 * emulator ran at that fraction of host speed; FF_PACE defaults to PACE.
 * Tab events are logged but not delivered: the WAV does not track emulated
 * time while Mednafen fast-forwards, so the emulator always runs normally and
 * FF_PACE stands in for the control's fast-forward.
 *
 * The WAV is the first file opened for writing whose path ends in ".wav",
 * through fopen or open. Byte counts include its 44-byte header. */
#include <SDL.h>
#include <fcntl.h>
#include <stdarg.h>
#include <stdatomic.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

struct input_event {
    unsigned milliseconds;
    int scancode;
    int pressed;
};

static struct input_event events[512];
static size_t count;
static size_t next_event;
static double targets[512];
static double pace = 1.0;
static double ff_pace;
static double offset_ms;
static _Atomic long long wav_bytes;
static _Atomic int wav_fd = -1;
static FILE *_Atomic wav_file;

static int is_wav(const char *path) {
    size_t length = path ? strlen(path) : 0;
    return length > 4 && strcmp(path + length - 4, ".wav") == 0;
}

static FILE *clock_fopen(const char *path, const char *mode) {
    FILE *file = fopen(path, mode);
    if (file && is_wav(path) && strchr(mode, 'w') && !atomic_load(&wav_file) &&
        atomic_load(&wav_fd) < 0)
        atomic_store(&wav_file, file);
    return file;
}

static int clock_open(const char *path, int flags, ...) {
    mode_t mode = 0;
    if (flags & O_CREAT) {
        va_list args;
        va_start(args, flags);
        mode = (mode_t)va_arg(args, int);
        va_end(args);
    }
    int fd = open(path, flags, mode);
    if (fd >= 0 && is_wav(path) && (flags & (O_WRONLY | O_RDWR)) &&
        !atomic_load(&wav_file) && atomic_load(&wav_fd) < 0)
        atomic_store(&wav_fd, fd);
    return fd;
}

static size_t clock_fwrite(const void *data, size_t size, size_t items, FILE *file) {
    size_t written = fwrite(data, size, items, file);
    if (file && file == atomic_load(&wav_file))
        atomic_fetch_add(&wav_bytes, (long long)(written * size));
    return written;
}

static ssize_t clock_write(int fd, const void *data, size_t size) {
    ssize_t written = write(fd, data, size);
    if (written > 0 && fd == atomic_load(&wav_fd))
        atomic_fetch_add(&wav_bytes, (long long)written);
    return written;
}

static void load_schedule(void) {
    const char *path = getenv("GOLD_SDL_REPLAY");
    if (!path)
        return;
    const char *driver = SDL_GetCurrentVideoDriver();
    if (!driver || strcmp(driver, "dummy") != 0) {
        fputs("GOLD_SDL_REPLAY requires SDL dummy video\n", stderr);
        exit(EXIT_FAILURE);
    }
    const char *text = getenv("GOLD_REPLAY_PACE");
    if (text)
        pace = strtod(text, NULL);
    ff_pace = pace;
    text = getenv("GOLD_REPLAY_FF_PACE");
    if (text)
        ff_pace = strtod(text, NULL);
    text = getenv("GOLD_REPLAY_OFFSET_MS");
    if (text)
        offset_ms = strtod(text, NULL);
    if (!(pace > 0.1 && pace <= 4.0) || !(ff_pace > 0.1 && ff_pace <= 8.0)) {
        fputs("GOLD_REPLAY_PACE or GOLD_REPLAY_FF_PACE out of range\n", stderr);
        exit(EXIT_FAILURE);
    }
    FILE *file = fopen(path, "r");
    if (!file) {
        perror(path);
        exit(EXIT_FAILURE);
    }
    struct input_event event;
    int scanned;
    while ((scanned = fscanf(file, "%u %d %d", &event.milliseconds,
                             &event.scancode, &event.pressed)) == 3) {
        if (count == SDL_arraysize(events) || event.scancode <= SDL_SCANCODE_UNKNOWN ||
            event.scancode >= SDL_NUM_SCANCODES ||
            (event.pressed != 0 && event.pressed != 1) ||
            (count && event.milliseconds < events[count - 1].milliseconds)) {
            fprintf(stderr, "invalid replay event in %s\n", path);
            exit(EXIT_FAILURE);
        }
        events[count++] = event;
    }
    fclose(file);
    if (scanned != EOF || !count) {
        fprintf(stderr, "missing or malformed replay events in %s\n", path);
        exit(EXIT_FAILURE);
    }
    double target = offset_ms;
    unsigned previous = 0;
    int fast = 0;
    for (size_t i = 0; i < count; i++) {
        target += (fast ? ff_pace : pace) * (events[i].milliseconds - previous);
        previous = events[i].milliseconds;
        targets[i] = target;
        if (events[i].scancode == SDL_SCANCODE_TAB && events[i].pressed)
            fast = !fast;
    }
    fprintf(stderr, "REPLAY_CLOCK wav pace=%.4f ff_pace=%.4f offset_ms=%.1f\n", pace,
            ff_pace, offset_ms);
}

static int replay_poll(SDL_Event *event) {
    static int initialized;
    if (!initialized && SDL_GetCurrentVideoDriver()) {
        load_schedule();
        initialized = 1;
    }
    const double emulated = (double)atomic_load(&wav_bytes) / 192.0;
    if (!event || next_event >= count || targets[next_event] > emulated)
        return SDL_PollEvent(event);

    const struct input_event input = events[next_event++];
    if (input.scancode == SDL_SCANCODE_TAB) {
        fprintf(stderr, "REPLAY_KEY %u %d %d wav_ms=%.1f withheld\n", input.milliseconds,
                input.scancode, input.pressed, emulated);
        return SDL_PollEvent(event);
    }
    memset(event, 0, sizeof(*event));
    event->type = input.pressed ? SDL_KEYDOWN : SDL_KEYUP;
    event->key.state = input.pressed ? SDL_PRESSED : SDL_RELEASED;
    event->key.keysym.scancode = (SDL_Scancode)input.scancode;
    fprintf(stderr, "REPLAY_KEY %u %d %d wav_ms=%.1f\n", input.milliseconds,
            input.scancode, input.pressed, emulated);
    return 1;
}

__attribute__((used, section("__DATA,__interpose")))
static const struct { const void *replacement; const void *original; } hooks[] = {
    {(const void *)replay_poll, (const void *)SDL_PollEvent},
    {(const void *)clock_fopen, (const void *)fopen},
    {(const void *)clock_open, (const void *)open},
    {(const void *)clock_fwrite, (const void *)fwrite},
    {(const void *)clock_write, (const void *)write},
};
