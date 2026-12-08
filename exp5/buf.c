/* 实验5 第1部分：两个相邻数组之间的越界写
 *
 * 讲义原文 #define N 16。这里用 #ifndef 保留同一个默认值，
 * 第二次编译时用 -DN=8 覆盖，源码只有一份。
 *
 * 讲义原文的笔误按原意修正：补 #include <stdio.h>，变量 int I 改为 int i，
 * 收尾 puts("n") 补反斜杠，return o 改为 return 0。
 *
 * 编译：
 *   gcc -m32 -O0 -fno-stack-protector -z execstack -o buf16 buf.c
 *   gcc -m32 -O0 -fno-stack-protector -z execstack -DN=8 -o buf8 buf.c
 */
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
