/* Sample Program 2: Control Flow, Strings,
   Relational & Logical Operators */
int calculateBonus(int years, float salary) {
    char grade = 'A';
    if (years >= 5 && salary <= 75000.50) {
        printf("Eligible for senior bonus!");
        salary += 5000.0;
    } else if (years != 0 || grade == 'B') {
        years--;
    }
    return 0;
}
