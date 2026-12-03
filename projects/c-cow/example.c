/* Course project: lab/ extension, not original Linux 0.11 source. */
#include <stdio.h>
#include <unistd.h>
#include <sys/wait.h>
#include <errno.h>
volatile int value = 1;
int main(void)
{
    int pid, r, status = 0;
    setbuf(stdout, 0);
    pid = fork();
    if (pid < 0) { perror("fork"); return 1; }
    if (!pid) {
        value = 2;
        printf("LAB_C child=%d\n", value);
        _exit(value == 2 ? 0 : 1);
    }
    do { r = waitpid(pid, &status, 0); }
    while (r < 0 && errno == EINTR);
    printf("LAB_C parent=%d status=%04x\n", value, status);
    if (r < 0 || value != 1 || status != 0) return 1;
    puts("LAB_C=PASS");
    return 0;
}
