/* Course project: lab/ extension, not original Linux 0.11 source. */
#include <stdio.h>
static long budget(int value)
{
    long r;
    __asm__ volatile ("int $0x80" : "=a" (r)
                      : "0" (74), "b" (value));
    return r;
}
int main(void)
{
    long p = budget(-1), a = budget(0), b = budget(4);
    printf("LAB_G priority=%ld budget=%ld carry=%ld\n", p, a, b);
    if (p <= 0 || budget(101) != -22) return 1;
    if (a == p && b == p + 2) puts("LAB_G=BASELINE");
    else if (a == 2*p && b == 2*p + 2) puts("LAB_G=PASS");
    else return 1;
    return 0;
}
