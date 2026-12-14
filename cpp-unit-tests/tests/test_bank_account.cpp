#define DOCTEST_CONFIG_IMPLEMENT_WITH_MAIN
#include "doctest.h"

#include <memory>

#include "bank_account.h"

using bank::BankAccount;
using bank::InsufficientFunds;
using bank::SavingsAccount;

// ---------------------------------------------------------------- creating an account
TEST_CASE("a new account starts with the opening balance") {
    BankAccount account("Asha", 500);
    CHECK(account.owner() == "Asha");
    CHECK(account.balance() == doctest::Approx(500));
}

TEST_CASE("the opening balance is zero by default") {
    CHECK(BankAccount("Asha").balance() == doctest::Approx(0));
}

TEST_CASE("an opening balance of exactly zero is allowed (boundary)") {
    CHECK_NOTHROW(BankAccount("Asha", 0));
}

TEST_CASE("a negative opening balance is rejected") {
    CHECK_THROWS_AS(BankAccount("Asha", -0.01), std::invalid_argument);
}

TEST_CASE("an empty owner name is rejected") {
    CHECK_THROWS_AS(BankAccount("", 100), std::invalid_argument);
}

// ---------------------------------------------------------------- deposits
TEST_CASE("a deposit increases the balance") {
    BankAccount account("Asha", 100);
    account.deposit(50.5);
    CHECK(account.balance() == doctest::Approx(150.5));
}

TEST_CASE("several deposits add up") {
    BankAccount account("Asha");
    account.deposit(10);
    account.deposit(20);
    account.deposit(30);
    CHECK(account.balance() == doctest::Approx(60));
}

TEST_CASE("a deposit of zero or less is rejected and the balance is unchanged") {
    BankAccount account("Asha", 100);
    CHECK_THROWS_AS(account.deposit(0), std::invalid_argument);
    CHECK_THROWS_AS(account.deposit(-5), std::invalid_argument);
    CHECK(account.balance() == doctest::Approx(100));
}

// ---------------------------------------------------------------- withdrawals
TEST_CASE("a withdrawal decreases the balance") {
    BankAccount account("Asha", 100);
    account.withdraw(30);
    CHECK(account.balance() == doctest::Approx(70));
}

TEST_CASE("withdrawing the whole balance leaves zero (boundary)") {
    BankAccount account("Asha", 100);
    account.withdraw(100);
    CHECK(account.balance() == doctest::Approx(0));
}

TEST_CASE("withdrawing slightly more than the balance fails (boundary)") {
    BankAccount account("Asha", 100);
    CHECK_THROWS_AS(account.withdraw(100.01), InsufficientFunds);
}

TEST_CASE("a failed withdrawal does not change the balance") {
    BankAccount account("Asha", 100);
    try {
        account.withdraw(500);
        FAIL("expected an exception");
    } catch (const InsufficientFunds&) {
    }
    CHECK(account.balance() == doctest::Approx(100));
}

TEST_CASE("the insufficient funds message names both amounts") {
    BankAccount account("Asha", 100);
    try {
        account.withdraw(250);
        FAIL("expected an exception");
    } catch (const InsufficientFunds& error) {
        const std::string message = error.what();
        CHECK(message.find("250") != std::string::npos);
        CHECK(message.find("100") != std::string::npos);
    }
}

TEST_CASE("a withdrawal of zero or less is rejected") {
    BankAccount account("Asha", 100);
    CHECK_THROWS_AS(account.withdraw(0), std::invalid_argument);
    CHECK_THROWS_AS(account.withdraw(-1), std::invalid_argument);
}

// ---------------------------------------------------------------- savings account
TEST_CASE("a normal account earns no interest") {
    CHECK(BankAccount("Asha", 1000).monthlyInterest() == doctest::Approx(0));
}

TEST_CASE("a savings account earns one twelfth of the yearly interest each month") {
    SavingsAccount account("Asha", 12000, 6);   // 6% a year on 12000 is 720, so 60 a month
    CHECK(account.monthlyInterest() == doctest::Approx(60));
}

TEST_CASE("adding the monthly interest increases the balance") {
    SavingsAccount account("Asha", 12000, 6);
    account.addMonthlyInterest();
    CHECK(account.balance() == doctest::Approx(12060));
}

TEST_CASE("interest on a zero balance is zero and adding it changes nothing") {
    SavingsAccount account("Asha", 0, 6);
    account.addMonthlyInterest();
    CHECK(account.balance() == doctest::Approx(0));
}

TEST_CASE("a rate of 0 and a rate of 100 are allowed, but 100.1 and -1 are not (boundaries)") {
    CHECK_NOTHROW(SavingsAccount("Asha", 100, 0));
    CHECK_NOTHROW(SavingsAccount("Asha", 100, 100));
    CHECK_THROWS_AS(SavingsAccount("Asha", 100, 100.1), std::invalid_argument);
    CHECK_THROWS_AS(SavingsAccount("Asha", 100, -1), std::invalid_argument);
}

TEST_CASE("a savings account keeps the rules of a normal account") {
    SavingsAccount account("Asha", 100, 5);
    account.deposit(50);
    account.withdraw(20);
    CHECK(account.balance() == doctest::Approx(130));
    CHECK_THROWS_AS(account.withdraw(1000), InsufficientFunds);
}

TEST_CASE("polymorphism: the right interest is used through a base class pointer") {
    std::unique_ptr<BankAccount> normal = std::make_unique<BankAccount>("Asha", 12000);
    std::unique_ptr<BankAccount> savings = std::make_unique<SavingsAccount>("Ravi", 12000, 6);
    CHECK(normal->monthlyInterest() == doctest::Approx(0));
    CHECK(savings->monthlyInterest() == doctest::Approx(60));
}

TEST_CASE("copying an account gives an independent account") {
    BankAccount first("Asha", 100);
    BankAccount second = first;
    second.deposit(50);
    CHECK(first.balance() == doctest::Approx(100));
    CHECK(second.balance() == doctest::Approx(150));
}
