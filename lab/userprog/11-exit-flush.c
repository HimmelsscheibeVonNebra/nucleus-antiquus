/* Course example added to lab/; not original Linux 0.11 source. */
#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>

int main(int argc, char **argv)
{
    static char buffer[BUFSIZ];

    setbuf(stdout, buffer);
    if (printf("pending\n") < 0)
        return 1;
    if (argc > 1 && argv[1][0] == 'u')
        _exit(0);
    exit(0);
}
