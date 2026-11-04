package com.example.bank.web;

import java.io.ByteArrayInputStream;
import java.io.ObjectInputStream;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.Base64;
import java.util.Map;
import javax.xml.parsers.DocumentBuilderFactory;
import org.springframework.web.bind.annotation.*;

@RestController
@RequestMapping("/api/documents")
public class DocumentController {
    private static final Path EXPORT_DIR = Path.of("/var/bank/exports");

    /** Imports a standing-order file (ISO 20022 XML) uploaded by the customer. */
    @PostMapping(value = "/import", consumes = "application/xml")
    Map<String, Object> importXml(@RequestBody byte[] xml) throws Exception {
        var doc = DocumentBuilderFactory.newInstance().newDocumentBuilder().parse(new ByteArrayInputStream(xml));
        return Map.of("orders", doc.getElementsByTagName("CdtTrfTxInf").getLength(),
                      "debtor", doc.getElementsByTagName("Nm").item(0).getTextContent());
    }

    /** Restores saved dashboard settings sent back by the web app. */
    @PostMapping("/settings")
    Object restoreSettings(@RequestBody Map<String, String> body) throws Exception {
        try (var in = new ObjectInputStream(new ByteArrayInputStream(Base64.getDecoder().decode(body.get("data"))))) {
            return in.readObject();
        }
    }

    /** Converts a statement to PDF with the system tool. */
    @PostMapping("/statement")
    Map<String, Object> statement(@RequestParam String month, @RequestParam String format) throws Exception {
        Process p = Runtime.getRuntime().exec(new String[]{"sh", "-c", "statement-tool --month " + month + " --format " + format});
        return Map.of("exit", p.waitFor());
    }

    @GetMapping("/exports/{name}")
    byte[] download(@PathVariable String name, @RequestParam(required = false) String file) throws Exception {
        return Files.readAllBytes(EXPORT_DIR.resolve(file != null ? file : name));
    }
}
