/* Course example added to lab/; not original Linux 0.11 source. */
#include <stdio.h>
#include <unistd.h>
#include <errno.h>

int main(void)
{
    char buffer[512];
    int n, done, r;

    for (;;) {
        n = read(0, buffer, sizeof(buffer));
        if (n < 0) {
            if (errno == EINTR)
                continue;
            perror("read");
            return 1;
        }
        if (n == 0)
            return 0;
        done = 0;
        while (done < n) {
            r = write(1, buffer + done, n - done);
            if (r < 0 && errno == EINTR)
                continue;
            if (r <= 0) {
                if (r < 0)
                    perror("write");
                else
                    fprintf(stderr, "write returned 0\n");
                return 1;
            }
            done += r;
        }
    }
}
