#pragma once
// A small class hierarchy used to practise unit testing in C++:
// encapsulation, inheritance, virtual functions and exceptions.

#include <stdexcept>
#include <string>

namespace bank {

/// Thrown when a withdrawal is bigger than the balance.
class InsufficientFunds : public std::runtime_error {
public:
    InsufficientFunds(double balance, double requested);
};

class BankAccount {
public:
    /// The owner name cannot be empty and the opening balance cannot be negative.
    explicit BankAccount(std::string owner, double openingBalance = 0.0);
    virtual ~BankAccount() = default;

    /// The amount must be more than zero.
    void deposit(double amount);

    /// The amount must be more than zero and not more than the balance.
    void withdraw(double amount);

    double balance() const { return balance_; }
    const std::string& owner() const { return owner_; }

    /// Interest earned in one month. A normal account earns nothing.
    virtual double monthlyInterest() const { return 0.0; }

private:
    std::string owner_;
    double balance_;
};

/// A savings account earns interest. The yearly rate is a percentage, from 0 to 100.
class SavingsAccount : public BankAccount {
public:
    SavingsAccount(std::string owner, double openingBalance, double yearlyRatePercent);

    double monthlyInterest() const override;

    /// Adds one month of interest to the balance.
    void addMonthlyInterest();

    double yearlyRatePercent() const { return yearlyRatePercent_; }

private:
    double yearlyRatePercent_;
};

}  // namespace bank
