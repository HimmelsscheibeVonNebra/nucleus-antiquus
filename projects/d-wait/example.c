/* Course project: lab/ extension, not original Linux 0.11 source. */
#include <stdio.h>
#include <unistd.h>
#include <sys/wait.h>
#include <errno.h>
int main(void)
{
    int pid, r, status = 0;
    pid = fork();
    if (pid < 0) { perror("fork"); return 1; }
    if (!pid) _exit(7);
    do { r = waitpid(pid, &status, 0); }
    while (r < 0 && errno == EINTR);
    printf("LAB_D status=%04x\n", status);
    if (r != pid || status != 0x700) return 1;
    puts("LAB_D=PASS");
    return 0;
}
