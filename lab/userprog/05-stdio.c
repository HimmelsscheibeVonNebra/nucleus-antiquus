/* Course example added to lab/; not original Linux 0.11 source. */
#include <stdio.h>
#include <unistd.h>

int main(void)
{
    static char buffer[BUFSIZ];

    setbuf(stdout, buffer);
    if (printf("A") < 0) {
        perror("printf");
        return 1;
    }
    if (write(1, "B", 1) != 1) {
        perror("write");
        return 1;
    }
    if (fflush(stdout) == EOF) {
        perror("fflush");
        return 1;
    }
    return 0;
}
