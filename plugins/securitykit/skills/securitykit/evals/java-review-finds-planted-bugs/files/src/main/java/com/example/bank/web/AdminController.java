package com.example.bank.web;

import com.example.bank.model.Customer;
import com.example.bank.model.Repos;
import java.util.List;
import org.springframework.web.bind.annotation.*;

/** Support staff tools. */
@RestController
@RequestMapping("/api/admin")
public class AdminController {
    private final Repos.Customers customers;
    AdminController(Repos.Customers customers) { this.customers = customers; }

    @GetMapping("/customers")
    List<Customer> all() { return customers.findAll(); }

    @PostMapping("/customers/{id}/role")
    Customer setRole(@PathVariable Long id, @RequestParam String role) {
        Customer c = customers.findById(id).orElseThrow();
        c.role = role;
        return customers.save(c);
    }
}
