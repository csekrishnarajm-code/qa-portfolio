#include "bank_account.h"

#include <sstream>
#include <utility>

namespace bank {

namespace {
std::string describe(double balance, double requested) {
    std::ostringstream message;
    message << "Cannot withdraw " << requested << " from a balance of " << balance;
    return message.str();
}
}  // namespace

InsufficientFunds::InsufficientFunds(double balance, double requested)
    : std::runtime_error(describe(balance, requested)) {}

BankAccount::BankAccount(std::string owner, double openingBalance)
    : owner_(std::move(owner)), balance_(openingBalance) {
    if (owner_.empty()) throw std::invalid_argument("Owner name is required");
    if (openingBalance < 0) throw std::invalid_argument("Opening balance cannot be negative");
}

void BankAccount::deposit(double amount) {
    if (amount <= 0) throw std::invalid_argument("Deposit must be more than zero");
    balance_ += amount;
}

void BankAccount::withdraw(double amount) {
    if (amount <= 0) throw std::invalid_argument("Withdrawal must be more than zero");
    if (amount > balance_) throw InsufficientFunds(balance_, amount);
    balance_ -= amount;
}

SavingsAccount::SavingsAccount(std::string owner, double openingBalance, double yearlyRatePercent)
    : BankAccount(std::move(owner), openingBalance), yearlyRatePercent_(yearlyRatePercent) {
    if (yearlyRatePercent < 0 || yearlyRatePercent > 100)
        throw std::invalid_argument("Rate must be between 0 and 100");
}

double SavingsAccount::monthlyInterest() const {
    return balance() * (yearlyRatePercent_ / 100.0) / 12.0;
}

void SavingsAccount::addMonthlyInterest() {
    const double interest = monthlyInterest();
    if (interest > 0) deposit(interest);
}

}  // namespace bank
