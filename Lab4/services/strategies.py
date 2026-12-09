from abc import ABC, abstractmethod


class AlertResult:
    """Результат перевірки: тип повідомлення та порушений поріг."""

    def __init__(self, message_type, threshold_value):
        self.message_type = message_type
        self.threshold_value = threshold_value


# ----------------------------------------------------------------------
# Strategy: спільний інтерфейс усіх правил перевірки
# ----------------------------------------------------------------------
class AlertStrategy(ABC):

    @abstractmethod
    def check(self, value, min_threshold, max_threshold):
        """Повертає AlertResult, якщо значення порушує правило, інакше None."""


# ----------------------------------------------------------------------
# Concrete strategies
# ----------------------------------------------------------------------
class MaxThresholdStrategy(AlertStrategy):
    """Спрацьовує, якщо значення вище максимального порогу."""

    def check(self, value, min_threshold, max_threshold):
        if max_threshold is not None and value > max_threshold:
            return AlertResult("HIGH", max_threshold)

        return None


class MinThresholdStrategy(AlertStrategy):
    """Спрацьовує, якщо значення нижче мінімального порогу."""

    def check(self, value, min_threshold, max_threshold):
        if min_threshold is not None and value < min_threshold:
            return AlertResult("LOW", min_threshold)

        return None


class RangeStrategy(AlertStrategy):
    """Спрацьовує, якщо значення виходить за межі діапазону [min; max]."""

    def check(self, value, min_threshold, max_threshold):
        if max_threshold is not None and value > max_threshold:
            return AlertResult("HIGH", max_threshold)

        if min_threshold is not None and value < min_threshold:
            return AlertResult("LOW", min_threshold)

        return None


# Реєстр стратегій: ключ зберігається в sensors.alert_strategy
STRATEGIES = {
    "none": None,
    "max": MaxThresholdStrategy,
    "min": MinThresholdStrategy,
    "range": RangeStrategy,
}


# ----------------------------------------------------------------------
# Context: працює зі стратегією лише через інтерфейс
# ----------------------------------------------------------------------
class AlertContext:

    def __init__(self, strategy=None):
        self._strategy = strategy

    def set_strategy(self, strategy):
        self._strategy = strategy

    def evaluate(self, value, min_threshold, max_threshold):
        if self._strategy is None:
            return None

        return self._strategy.check(value, min_threshold, max_threshold)

    @classmethod
    def for_key(cls, key):
        """Створює контекст зі стратегією за ключем із БД."""
        strategy_class = STRATEGIES.get(key)

        return cls(strategy_class() if strategy_class else None)
