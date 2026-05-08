import java.util.Scanner;

class EvenOdd{


    void identifyEvenOdd(int a){
        if(a % 2 == 0){
            System.out.println("Number you enter is even");
        }else{
            System.out.println("Number you entered is odd");
        }
    }
    public static void main(String [] agrs){
        Scanner sc = new Scanner(System.in);
        System.out.println("Enter the number : ");
        int number = sc.nextInt();
        EvenOdd eo = new EvenOdd();
        eo.identifyEvenOdd(number);
    }
}