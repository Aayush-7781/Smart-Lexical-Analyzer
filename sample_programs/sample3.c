// Sample Program 3: Deliberate Lexical Errors for Testing
int main() {
    int validVar = 100;
    int 99invalidId = 50;
    float badNum = 12.34.56;
    char *msg = "Unterminated string literal;
    char ch = 'unterminated;
    int bonus = validVar @ 20;
    /* Unterminated multi-line comment starts here
       and never closes before EOF
