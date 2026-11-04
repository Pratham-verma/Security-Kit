package com.example.bank.model;

import jakarta.persistence.*;
import java.math.BigDecimal;

@Entity
public class Account {
    @Id @GeneratedValue public Long id;
    public Long customerId;
    public String iban;
    public BigDecimal balance;
    public BigDecimal dailyLimit = new BigDecimal("2000");
}
