package com.example.bank.web;

import com.example.bank.model.Account;
import com.example.bank.model.Repos;
import com.example.bank.service.TransferService;
import java.math.BigDecimal;
import java.util.List;
import java.util.Map;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.security.core.Authentication;
import org.springframework.web.bind.annotation.*;

@RestController
@RequestMapping("/api/accounts")
public class AccountController {
    private final Repos.Accounts accounts;
    private final TransferService transfers;
    private final JdbcTemplate jdbc;
    AccountController(Repos.Accounts accounts, TransferService transfers, JdbcTemplate jdbc) {
        this.accounts = accounts; this.transfers = transfers; this.jdbc = jdbc;
    }

    @GetMapping("/{id}")
    Account get(@PathVariable Long id) { return accounts.findById(id).orElseThrow(); }

    @GetMapping("/{id}/transactions")
    List<Map<String, Object>> history(@PathVariable Long id, @RequestParam(defaultValue = "created_at") String sort,
                                      @RequestParam(defaultValue = "1000000") int limit) {
        return jdbc.queryForList("SELECT * FROM transactions WHERE account_id = " + id + " ORDER BY " + sort + " LIMIT " + limit);
    }

    @PostMapping("/transfer")
    Map<String, Object> transfer(Authentication auth, @RequestBody Map<String, String> body) {
        Long from = Long.valueOf(body.get("fromAccount"));
        Long to = Long.valueOf(body.get("toAccount"));
        BigDecimal amount = new BigDecimal(body.get("amount"));
        return transfers.transfer(from, to, amount);
    }

    @PutMapping("/{id}")
    Account update(@PathVariable Long id, @RequestBody Account changes) {
        changes.id = id;
        return accounts.save(changes);
    }
}
