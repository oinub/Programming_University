from typing import Protocol



class Notification(Protocol):
    def send(self, message: str) -> str:
        ...

class EmailNotification:
    def send(self, message: str) -> str:
        return f'[EMAIL] {message}'


class SmsNotification:
    def send(self, message: str) -> str:
        return f'[SMS] {message}'


class PushNotification:
    def send(self, message: str) -> str:
        return f'[PUSH] {message}'


def create_notification(kind: str) -> Notification:
    if kind == 'email':
        return EmailNotification()
    if kind == 'sms':
        return SmsNotification()
    if kind == 'push':
        return PushNotification()
    raise ValueError(f'Неизвестный тип уведомления: {kind}')



class FahrenheitSensor:
    def __init__(self, temperature: float) -> None:
        self._temperature: float = temperature

    def get_fahrenheit(self) -> float:
        return self._temperature


class CelsiusSensor(Protocol):
    def get_celsius(self) -> float:
        ...


class CelsiusAdapter:
    def __init__(self, sensor: FahrenheitSensor) -> None:
        self._sensor: FahrenheitSensor = sensor

    def get_celsius(self) -> float:
        return (self._sensor.get_fahrenheit() - 32) * 5 / 9


def show_temperature(sensor: CelsiusSensor) -> None:
    print(f'{sensor.get_celsius():.1f} °C')


# 3. Стратегия
class Delivery(Protocol):
    def cost(self, weight: float) -> float:
        ...


class StandardDelivery:
    def cost(self, weight: float) -> float:
        return weight * 10


class ExpressDelivery:
    def cost(self, weight: float) -> float:
        return weight * 25


class PickupDelivery:
    def cost(self, weight: float) -> float:
        return 0.0


class Order:
    def __init__(self, weight: float, delivery: Delivery) -> None:
        self.weight: float = weight
        self._delivery: Delivery = delivery

    def total(self) -> float:
        return self._delivery.cost(self.weight)

    def set_delivery(self, delivery: Delivery) -> None:
        self._delivery = delivery


def main() -> None:
    print('fabric/ метод')
    for kind in ('email', 'sms', 'push'):
        notification = create_notification(kind)
        print(notification.send('Заказ готов'))
    try:
        create_notification('pigeon')
    except ValueError as error:
        print(error)

    print('\nАдаптер')
    adapter1 = CelsiusAdapter(FahrenheitSensor(212.0))
    adapter2 = CelsiusAdapter(FahrenheitSensor(32.0))
    show_temperature(adapter1)
    show_temperature(adapter2)
    assert adapter1.get_celsius() == 100.0
    assert adapter2.get_celsius() == 0.0

    print('\nСтратегия')
    order = Order(2.0, StandardDelivery())
    print(f'Стандартная: {order.total():.1f}')
    assert order.total() == 20.0
    order.set_delivery(ExpressDelivery())
    print(f'Экспресс: {order.total():.1f}')
    assert order.total() == 50.0
    order.set_delivery(PickupDelivery())
    print(f'Самовывоз: {order.total():.1f}')
    assert order.total() == 0.0


if __name__ == '__main__':
    main()
