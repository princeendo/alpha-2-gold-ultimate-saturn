/* Feed a timed key schedule to this process only, using SDL dummy video. */
#include <SDL.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

struct input_event {
    unsigned milliseconds;
    int scancode;
    int pressed;
};

static struct input_event events[512];
static size_t count;
static size_t next_event;
static Uint64 start;

static void load_schedule(void) {
    const char *path = getenv("GOLD_SDL_REPLAY");
    if (!path)
        return;
    const char *driver = SDL_GetCurrentVideoDriver();
    if (!driver || strcmp(driver, "dummy") != 0) {
        fputs("GOLD_SDL_REPLAY requires SDL dummy video\n", stderr);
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
}

static int replay_poll(SDL_Event *event) {
    static int initialized;
    if (!initialized && SDL_GetCurrentVideoDriver()) {
        load_schedule();
        start = SDL_GetTicks64();
        initialized = 1;
    }
    const Uint64 elapsed = SDL_GetTicks64() - start;
    if (!event || next_event >= count || events[next_event].milliseconds > elapsed)
        return SDL_PollEvent(event);

    const struct input_event input = events[next_event++];
    memset(event, 0, sizeof(*event));
    event->type = input.pressed ? SDL_KEYDOWN : SDL_KEYUP;
    event->key.state = input.pressed ? SDL_PRESSED : SDL_RELEASED;
    event->key.keysym.scancode = (SDL_Scancode)input.scancode;
    fprintf(stderr, "REPLAY_KEY %llu %d %d\n", (unsigned long long)elapsed,
            input.scancode, input.pressed);
    return 1;
}

__attribute__((used, section("__DATA,__interpose")))
static const struct { const void *replacement; const void *original; } hooks[] = {
    {(const void *)replay_poll, (const void *)SDL_PollEvent},
};
