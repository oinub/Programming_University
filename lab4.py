from typing import ClassVar, Protocol, runtime_checkable, override


class BankAccount:
    def __init__(self, owner: str, pin: str, balance: float = 0.0) -> None:
        if balance < 0:
            raise ValueError('начальный баланс неможет быть отрицательным')
        self.owner: str = owner
        self.__pin: str = pin
        self._balance: float = float(balance)

    @property
    def balance(self) -> float:
        return self._balance

    def check_pin(self, pin: str) -> bool:
        return self.__pin == pin

    def deposit(self, amount: float) -> None:
        if amount <= 0:
            raise ValueError('Сумма пополнения должна быть положительной')
        self._balance += amount

    def withdraw(self, amount: float, pin: str) -> None:
        if not self.check_pin(pin):
            raise ValueError('Неверный ПИН-код')
        if amount <= 0:
            raise ValueError('Сумма снятия должна быть положительной')
        if amount > self._balance:
            raise ValueError('Недостаточно средств')
        self._balance -= amount


class SavingsAccount(BankAccount):
    interest_rate: ClassVar[float] = 0.10

    def __init__(self, owner: str, pin: str, balance: float = 0.0) -> None:
        super().__init__(owner, pin, balance)

    def add_interest(self) -> None:
        self._balance += self._balance * self.interest_rate

    @override
    def withdraw(self, amount: float, pin: str) -> None:
        if amount > self._balance / 2:
            raise ValueError('Нельзя снять больше половины баланса')
        super().withdraw(amount, pin)


@runtime_checkable
class SupportsDeposit(Protocol):
    def deposit(self, amount: float) -> None:
        ...


class Wallet:
    def __init__(self) -> None:
        self.money: float = 0.0

    def deposit(self, amount: float) -> None:
        if amount <= 0:
            raise ValueError('Сумма должна быть положительной')
        self.money += amount


def transfer(source: BankAccount, target: SupportsDeposit, amount: float, pin: str) -> None:
    source.withdraw(amount, pin)
    target.deposit(amount)


def main() -> None:
    print('--- Обычный счёт ---')
    account = BankAccount('Иван', '1234', 1000)
    account.deposit(500)
    account.withdraw(200, '1234')
    print('Баланс:', account.balance)
    assert account.balance == 1300.0
    print('Проверка ПИН:', account.check_pin('1234'))

    try:
        BankAccount('Иван', '1234', -100)
    except ValueError as error:
        print(error)
    try:
        account.withdraw(100, '9999')
    except ValueError as error:
        print(error)
    try:
        account.withdraw(2000, '1234')
    except ValueError as error:
        print(error)
    try:
        account.deposit(0)
    except ValueError as error:
        print(error)
    try:
        account.withdraw(-10, '1234')
    except ValueError as error:
        print(error)
    try:

        account.balance = 100
    except AttributeError as error:
        print(error)
    try:
        print(account.__pin)
    except AttributeError as error:
        print(error)
    print('Доступ через искажённое имя:', getattr(account, '_BankAccount__pin'))

    print('\nНакопительный счёт ')
    savings = SavingsAccount('Мария', '0000', 10000)
    savings.add_interest()
    print('После начисления:', savings.balance)
    assert savings.balance == 11000.0
    try:
        savings.withdraw(6000, '0000')
    except ValueError as error:
        print(error)
    savings.withdraw(5000, '0000')
    print('После снятия:', savings.balance)
    assert savings.balance == 6000.0
    print('issubclass:', issubclass(SavingsAccount, BankAccount))
    print('Обычный счёт:', isinstance(account, BankAccount), isinstance(account, SavingsAccount))
    print('Накопительный:', isinstance(savings, BankAccount), isinstance(savings, SavingsAccount))

    print('\nПротокол и перевод')
    wallet = Wallet()
    print('Wallet поддерживает deposit:', isinstance(wallet, SupportsDeposit))
    print('BankAccount поддерживает deposit:', isinstance(account, SupportsDeposit))
    transfer(account, wallet, 300, '1234')
    print('Баланс счёта:', account.balance, 'Кошелёк:', wallet.money)
    assert account.balance == 1000.0 and wallet.money == 300.0
    transfer(account, savings, 100, '1234')
    print('Перевод на другой счёт:', account.balance, savings.balance)
    assert account.balance == 900.0 and savings.balance == 6100.0


if __name__ == '__main__':
    main()
