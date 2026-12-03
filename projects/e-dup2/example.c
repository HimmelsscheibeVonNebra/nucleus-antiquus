/* Course project: lab/ extension, not original Linux 0.11 source. */
#include <stdio.h>
#include <fcntl.h>
#include <unistd.h>
int main(void)
{
    int fd, r, w, target, invalid, valid;
    fd = open("/tmp/dup.log", O_WRONLY|O_CREAT|O_TRUNC, 0644);
    if (fd < 0) { perror("open"); return 1; }
    r = dup2(fd, fd);
    w = write(fd, "x", 1);
    if (r < 0 && w < 0) { puts("LAB_E=BASELINE"); return 0; }
    if (r != fd || w != 1) return 1;
    target = dup(fd);
    if (target < 0) return 1;
    invalid = dup2(99, target);
    w = write(target, "y", 1);
    valid = dup2(fd, target);
    if (invalid != -1 || w != 1 || valid != target) return 1;
    if (close(target) < 0 || close(fd) < 0) return 1;
    puts("LAB_E=PASS");
    return 0;
}
