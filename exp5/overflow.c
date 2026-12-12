#include <stdio.h>
#include <string.h>

/* 禁止内联 便于反汇编观察栈帧 */
#define NOINLINE __attribute__((noinline))

/* buffer 之后依次是保存的 ebp 与返回地址 */
NOINLINE void outputs(char *str)
{
    char buffer[16];

    strcpy(buffer, str);
    printf("%s\n", buffer);
}

NOINLINE void hacker(void)
{
    printf("being hackerd\n");
}

int main(void)
{
    char badstr[] = "0123456789ABCDEFXXXX1234";
    int *p = (int *)&badstr[20];

    *p = (int)&hacker;

    outputs(badstr);

    return 0;
}
