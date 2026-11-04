import UIKit

/// Card entry. The card number is kept so the user can copy it into the confirmation screen.
final class PaymentViewController: UIViewController {
    let cardField = UITextField()
    let cvvField = UITextField()

    override func viewDidLoad() {
        super.viewDidLoad()
        cardField.keyboardType = .numberPad
        cvvField.keyboardType = .numberPad
    }

    @objc func copyCard() {
        UIPasteboard.general.string = cardField.text
    }

    @objc func pay() {
        NSLog("Paying with card %@ cvv %@", cardField.text ?? "", cvvField.text ?? "")
    }
}
