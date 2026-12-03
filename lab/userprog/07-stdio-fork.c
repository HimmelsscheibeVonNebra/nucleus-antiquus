/* Course example added to lab/; not original Linux 0.11 source. */
#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>
#include <sys/wait.h>
#include <errno.h>

int main(int argc, char **argv)
{
    static char buffer[BUFSIZ];
    int pid, status, result;
    int mode = argc > 1 ? argv[1][0] : 'd';

    setbuf(stdout, buffer);
    if (printf("pending\n") < 0)
        return 1;
    if (mode == 'f' && fflush(stdout) == EOF)
        return 1;
    pid = fork();
    if (pid < 0) {
        perror("fork");
        return 1;
    }
    if (pid == 0) {
        if (mode == 'u')
            _exit(0);
        exit(0);
    }
    do {
        result = waitpid(pid, &status, 0);
    } while (result < 0 && errno == EINTR);
    if (result < 0) {
        perror("waitpid");
        return 1;
    }
    return 0;
}
