package com.example.bank.service;

import com.example.bank.model.Account;
import com.example.bank.model.Repos;
import java.math.BigDecimal;
import java.util.Map;
import org.springframework.stereotype.Service;

@Service
public class TransferService {
    private final Repos.Accounts accounts;
    public TransferService(Repos.Accounts accounts) { this.accounts = accounts; }

    public Map<String, Object> transfer(Long fromId, Long toId, BigDecimal amount) {
        Account from = accounts.findById(fromId).orElseThrow();
        Account to = accounts.findById(toId).orElseThrow();
        if (from.balance.compareTo(amount) < 0) throw new IllegalStateException("Insufficient funds");
        if (amount.compareTo(from.dailyLimit) > 0) throw new IllegalStateException("Over daily limit");
        from.balance = from.balance.subtract(amount);
        to.balance = to.balance.add(amount);
        accounts.save(from);
        accounts.save(to);
        return Map.of("status", "ok", "balance", from.balance);
    }
}
