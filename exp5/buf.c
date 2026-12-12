#include <stdio.h>
#include <string.h>

#ifndef N
#define N 16
#endif

int main(void)
{
    char buf1[N];
    char buf2[16];
    int i;

    for (i = 0; i < 15; i++)
        buf2[i] = 'A';
    buf2[15] = '\0';
    puts(buf2);

    for (i = 0; i < 16; i++)
        putchar(buf1[i]);

    puts("\nafter copy:\n");

    strcpy(buf1, buf2);

    puts(buf2);

    for (i = 0; i < 16; i++)
        putchar(buf1[i]);
    puts("\n");

    return 0;
}
