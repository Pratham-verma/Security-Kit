package com.example.bank.model;

import jakarta.persistence.*;

@Entity
public class Customer {
    @Id @GeneratedValue public Long id;
    public String email;
    public String fullName;
    public String passwordHash;
    public String role = "CUSTOMER";
    public boolean kycVerified;
    public String resetToken;
}
