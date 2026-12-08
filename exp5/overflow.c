/* 实验5 第2部分：用 strcpy 覆盖返回地址
 *
 * 讲义原文的笔误按原意修正：补 #include <stdio.h>，#includ 改为 #include，
 * hacker 的 printf 补分号，*p = &hacker 改为 *p = (int)&hacker。
 *
 * 编译：
 *   gcc -m32 -O0 -fno-stack-protector -z execstack -o overflow overflow.c
 */
#include <stdio.h>
#include <string.h>

/* 禁止内联，保证 hacker 有独立入口地址 */
#define NOINLINE __attribute__((noinline))

/* 局部数组 buffer[16] 后面依次是保存的 ebp 与返回地址 */
NOINLINE void outputs(char *str)
{
    char buffer[16];

    strcpy(buffer, str);
    printf("%s\n", buffer);
}

/* 返回地址被改写后跳转到的目标 */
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
