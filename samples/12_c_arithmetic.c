#include <stdio.h>

int main(void) {
    int first = 12;
    int second = 5;
    int quotient = first / second;
    int remainder = first % second;

    char grade = 'A';
    printf("%d %d %c\n", quotient, remainder, grade);
    return 0;
}
