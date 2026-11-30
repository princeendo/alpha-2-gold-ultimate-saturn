#include <errno.h>
#include <fcntl.h>
#include <limits.h>
#include <stdio.h>
#include <string.h>
#include <unistd.h>

static int is_track(int fd) {
    char path[PATH_MAX];
    return fcntl(fd, F_GETPATH, path) == 0 && strstr(path, "(Track 1).bin") != NULL;
}

static size_t trace_fread(void *data, size_t size, size_t count, FILE *source) {
    const int fd = fileno(source);
    const int tracked = fd >= 0 && is_track(fd);
    const long offset = tracked ? ftell(source) : -1;
    const size_t result = fread(data, size, count, source);
    const int saved_errno = errno;
    if (tracked && offset >= 0 && result) {
        dprintf(STDERR_FILENO, "DISC_READ %ld %zu\n", offset, result * size);
    }
    errno = saved_errno;
    return result;
}

static ssize_t trace_read(int fd, void *data, size_t count) {
    const int tracked = is_track(fd);
    const off_t offset = tracked ? lseek(fd, 0, SEEK_CUR) : -1;
    const ssize_t result = read(fd, data, count);
    const int saved_errno = errno;
    if (tracked && offset >= 0 && result > 0) {
        dprintf(STDERR_FILENO, "DISC_READ %lld %zd\n", (long long)offset, result);
    }
    errno = saved_errno;
    return result;
}

__attribute__((used, section("__DATA,__interpose")))
static const struct { const void *replacement; const void *original; } hooks[] = {
    {(const void *)trace_fread, (const void *)fread},
    {(const void *)trace_read, (const void *)read},
};
