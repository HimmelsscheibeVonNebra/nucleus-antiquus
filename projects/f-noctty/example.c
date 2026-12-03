/* Course project: lab/ extension, not original Linux 0.11 source. */
#include <stdio.h>
#include <unistd.h>
#include <fcntl.h>
#include <sys/wait.h>
#include <errno.h>
int main(void)
{
    int pid, r, status, fd, ctl, error;
    setbuf(stdout, 0);
    pid = fork();
    if (pid < 0) return 1;
    if (!pid) {
        if (setsid() < 0) _exit(1);
        fd = open("/dev/tty0", O_RDWR|O_NOCTTY, 0);
        if (fd < 0) _exit(2);
        ctl = open("/dev/tty", O_RDWR, 0);
        error = errno;
        if (ctl >= 0) puts("LAB_F=BASELINE");
        else if (error == EPERM) puts("LAB_F=PASS");
        else _exit(3);
        _exit(0);
    }
    do { r = waitpid(pid, &status, 0); }
    while (r < 0 && errno == EINTR);
    return r == pid && status == 0 ? 0 : 1;
}
