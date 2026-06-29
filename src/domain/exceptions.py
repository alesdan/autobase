from typing import final


@final
class EntityEmptyFieldError(Exception): ...


@final
class EntityFieldTooLongError(Exception): ...


@final
class EntityFieldTooShortError(Exception): ...


@final
class EntityFieldHaveInvalidCharactersError(Exception): ...
