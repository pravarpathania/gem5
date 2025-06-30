#include <stdio.h>
#include <stdlib.h>

#define SIZE (512* 1024)  // 512kB

int main() {
    unsigned int *arr = malloc(SIZE * sizeof(unsigned int));
    if (!arr) {
        printf("malloc failed\n");
        return 1;
    }

    for (unsigned int i = 0; i < SIZE; i++)
        arr[i] = i;

    unsigned int sum = 0;
    for (unsigned int i = 0; i < SIZE; i += 16)
        sum += arr[i];

    printf("Sum: %u\n", sum);
    free(arr);
    return 0;
}
