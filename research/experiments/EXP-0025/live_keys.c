#include <SDL.h>
#include <fcntl.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

struct key_event {
    int32_t scancode;
    int32_t pressed;
};

static int live_poll(SDL_Event *event) {
    static int input = -1;
    const char *driver = SDL_GetCurrentVideoDriver();

    if (input < 0 && driver) {
        const char *fifo = getenv("GOLD_KEY_FIFO");
        if (!fifo || strcmp(driver, "dummy") != 0) {
            fputs("GOLD_KEY_FIFO requires the SDL dummy driver\n", stderr);
            exit(EXIT_FAILURE);
        }
        input = open(fifo, O_RDONLY | O_NONBLOCK);
        if (input < 0) {
            perror(fifo);
            exit(EXIT_FAILURE);
        }
    }

    struct key_event key;
    if (!event || input < 0 || read(input, &key, sizeof(key)) != sizeof(key))
        return SDL_PollEvent(event);

    memset(event, 0, sizeof(*event));
    event->type = key.pressed ? SDL_KEYDOWN : SDL_KEYUP;
    event->key.state = key.pressed ? SDL_PRESSED : SDL_RELEASED;
    event->key.keysym.scancode = (SDL_Scancode)key.scancode;
    fprintf(stderr, "LIVE_KEY %llu %d %d\n",
            (unsigned long long)SDL_GetTicks64(), key.scancode, key.pressed);
    return 1;
}

__attribute__((used, section("__DATA,__interpose")))
static const struct { const void *replacement; const void *original; } hooks[] = {
    {(const void *)live_poll, (const void *)SDL_PollEvent},
};
