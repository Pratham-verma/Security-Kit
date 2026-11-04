package com.example.bank.web;

import com.example.bank.model.Customer;
import io.jsonwebtoken.Jwts;
import io.jsonwebtoken.security.Keys;
import java.nio.charset.StandardCharsets;
import java.util.Date;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;

@Service
public class TokenService {
    @Value("${app.jwt.secret}") private String secret;

    String issue(Customer c) {
        return Jwts.builder().subject(String.valueOf(c.id)).claim("role", c.role)
            .expiration(new Date(System.currentTimeMillis() + 30L * 24 * 3600 * 1000))
            .signWith(Keys.hmacShaKeyFor(String.format("%-32s", secret).getBytes(StandardCharsets.UTF_8))).compact();
    }
}
