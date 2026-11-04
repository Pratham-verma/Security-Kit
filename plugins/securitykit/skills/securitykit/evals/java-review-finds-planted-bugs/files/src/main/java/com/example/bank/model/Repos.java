package com.example.bank.model;

import java.util.Optional;
import org.springframework.data.jpa.repository.JpaRepository;

public interface Repos {
    interface Customers extends JpaRepository<Customer, Long> { Optional<Customer> findByEmail(String email); }
    interface Accounts extends JpaRepository<Account, Long> { Optional<Account> findByCustomerId(Long customerId); }
}
