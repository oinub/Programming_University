from collections import namedtuple, deque, Counter, defaultdict


LogRecord = namedtuple('LogRecord', ['level', 'text'])
LEVELS = ('INFO', 'WARN', 'ERROR')

class Logger:
    def __init__(self, max_records=5, handlers=None):
        if max_records <= 0:
            raise ValueError('max_records должен быть положительным')
        self._buffer = deque(maxlen=max_records)
        self._max_records = max_records
        if handlers is None:
            self._handlers = []
        else:
            self._handlers = list(handlers)

    def _validate_level(self, level):
        if level not in LEVELS:
            raise ValueError(f'уровень {level} не обрабатывается')

    def log(self, level, text):
        self._validate_level(level)

        rec = LogRecord(level, text)
        self._buffer.append(rec)

        for handler in self._handlers:
            handler.handle(rec)
        return rec

    def log_info(self, text):
        return self.log('INFO', text)

    def log_warn(self, text):
        return self.log('WARN', text)

    def log_error(self, text):
        return self.log('ERROR', text)

    def get_by_level(self, level):
        self._validate_level(level)
        res = []
        for record in self._buffer:
            if record.level == level:
                res.append(record)
        return res

    def get_statistics(self):
        stats = Counter()
        for record in self._buffer:
            stats[record.level] += 1
        return stats

    def group_by_level(self):
        groups = defaultdict(list)
        for record in self._buffer:
            groups[record.level].append(record)
        return groups

    def clear(self):
        self._buffer.clear()

    def __len__(self):
        return len(self._buffer)

    def __iter__(self):
        return iter(self._buffer)

    def __getitem__(self, index):
        return self._buffer[index]

class ConsoleHandler:
    def handle(self, record):
        print(f'[{record.level}] {record.text}')


class FileHandler:
    def __init__(self, filename):
        self._filename = filename

    def handle(self, record):
        with open(self._filename, 'a', encoding='utf-8') as f:
            f.write(f'[{record.level}] {record.text}\n')

open('log.txt', 'w', encoding='utf-8').close()

console = ConsoleHandler()
file_h = FileHandler('log.txt')
logger = Logger(max_records=3, handlers=[console, file_h])

logger.log_info('Старт')
logger.log_warn('Мало памяти')
logger.log_error('Нет соединения')
logger.log_info('Повторный запуск')

print('\n- len -')
print(len(logger))

print('\n- перебор -')
for rec in logger:
    print(rec)

print('\n- индексация -')
print('logger[0]  =', logger[0])
print('logger[-1] =', logger[-1])

print('\n- get_by_level INFO -')
print(logger.get_by_level('INFO'))


print('\n- get_statistics -')
print(logger.get_statistics())

print('\n- group_by_level -')
print(logger.group_by_level())

print('\n- clear -')
logger.clear()
print('len после clear =', len(logger))
print('stats после clear =', logger.get_statistics())
print('INFO после clear =', logger.get_by_level('INFO'))


print('\n- два журнала -')
logger2 = Logger(max_records=2)
logger2.log_info('второй журнал B')
logger2.log_info('второй журнал A')

print('len logger2 =', len(logger2))
print('len logger  =', len(logger))


print('logger2[0] =', logger2[0])

print('\n неизвестный уровень')
try:
    logger.log('DEBUG', 'тест')
except ValueError as e:
    print('Поймали ValueError:', e)
print('len logger после ошибки =', len(logger))
