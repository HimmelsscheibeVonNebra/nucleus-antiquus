/* Course project: lab/ extension, not original Linux 0.11 source. */
#include <stdio.h>
#include <unistd.h>
int main(void)
{
    long r;
    __asm__ volatile ("int $0x80" : "=a" (r)
                      : "0" (74), "b" (7));
    printf("LAB_B raw=%ld pid=%d\n", r, getpid());
    if (r == getpid() + 7)
        puts("LAB_B=PASS");
    else if (r == -1)
        puts("LAB_B=BASELINE");
    else
        return 1;
    return 0;
}
