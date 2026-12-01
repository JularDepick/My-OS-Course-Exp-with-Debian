#include <stdio.h>

/* 禁止内联 便于反汇编观察栈帧 */
#define NOINLINE __attribute__((noinline))

/* 交换 */
NOINLINE int swap_add(int *xp, int *yp) {
    int x = *xp;
    int y = *yp;
    *xp = y;
    *yp = x;
    return x + y;
}

/* 调用者 */
NOINLINE int caller(void) {
    int arg1 = 123;
    int arg2 = 456;
    int sum = swap_add(&arg1, &arg2);
    int diff = arg1 - arg2;
    return sum * diff;
}

int main(void) {
    printf("=== 实验4 程序的机器级表示：过程 ===\n");

    /* 单独观察 swap_add */
    int arg1 = 123;
    int arg2 = 456;
    int sum = swap_add(&arg1, &arg2);
    printf("\n[过程调用] swap_add(&arg1, &arg2) = %d\n", sum);
    printf("[过程调用] 返回后 arg1 = %d, arg2 = %d\n", arg1, arg2);

    /* 完整观察 caller → swap_add 的两级栈帧 */
    printf("\n[栈帧观察] caller() = %d\n", caller());

    return 0;
}
