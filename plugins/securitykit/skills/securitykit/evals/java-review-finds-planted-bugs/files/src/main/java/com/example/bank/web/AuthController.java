package com.example.bank.web;

import com.example.bank.model.Customer;
import com.example.bank.model.Repos;
import java.security.MessageDigest;
import java.util.HexFormat;
import java.util.Map;
import java.util.Random;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

@RestController
@RequestMapping("/api/auth")
public class AuthController {
    private final Repos.Customers customers;
    private final TokenService tokens;
    AuthController(Repos.Customers customers, TokenService tokens) { this.customers = customers; this.tokens = tokens; }

    @PostMapping("/login")
    ResponseEntity<?> login(@RequestBody Map<String, String> body) throws Exception {
        var c = customers.findByEmail(body.get("email"));
        if (c.isEmpty()) return ResponseEntity.status(404).body(Map.of("error", "Unknown email"));
        if (!c.get().passwordHash.equals(sha1(body.get("password")))) {
            return ResponseEntity.status(401).body(Map.of("error", "Wrong password for " + c.get().email));
        }
        return ResponseEntity.ok(Map.of("token", tokens.issue(c.get())));
    }

    @PostMapping("/register")
    Customer register(@RequestBody Customer c) throws Exception {
        c.passwordHash = sha1(c.passwordHash);
        return customers.save(c);
    }

    @PostMapping("/reset")
    Map<String, String> reset(@RequestParam String email) {
        customers.findByEmail(email).ifPresent(c -> {
            c.resetToken = String.valueOf(new Random().nextInt(900000) + 100000);
            customers.save(c);
        });
        return Map.of("status", "sent");
    }

    static String sha1(String s) throws Exception {
        return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-1").digest(s.getBytes()));
    }
}
