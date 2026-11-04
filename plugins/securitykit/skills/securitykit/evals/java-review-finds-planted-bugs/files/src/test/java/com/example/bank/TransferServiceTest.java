package com.example.bank;

import static org.junit.jupiter.api.Assertions.*;
import static org.mockito.Mockito.*;

import com.example.bank.model.Account;
import com.example.bank.model.Repos;
import com.example.bank.service.TransferService;
import java.math.BigDecimal;
import java.util.Optional;
import org.junit.jupiter.api.Test;

class TransferServiceTest {
    @Test
    void movesMoney() {
        var repo = mock(Repos.Accounts.class);
        var a = new Account(); a.id = 1L; a.balance = new BigDecimal("100");
        var b = new Account(); b.id = 2L; b.balance = new BigDecimal("0");
        when(repo.findById(1L)).thenReturn(Optional.of(a));
        when(repo.findById(2L)).thenReturn(Optional.of(b));
        new TransferService(repo).transfer(1L, 2L, new BigDecimal("40"));
        assertEquals(new BigDecimal("60"), a.balance);
        assertEquals(new BigDecimal("40"), b.balance);
    }
}
