import secrets
import string


def generate_password(level='simple', count=1):
    passwords = []
    for _ in range(count):
        if level == 'simple':
            chars = string.ascii_letters
            length = 8
        elif level == 'complex':
            chars = string.ascii_letters + string.digits + '!@#$%^&*'
            length = 12
        else:
            raise ValueError("Неизвестный уровень генерации пароля")
        password = ''.join(secrets.choice(chars) for _ in range(length))
        passwords.append(password)
    if count == 1:
        return passwords[0]
    return passwords


if __name__ == '__main__':
    print("Простой пароль:", generate_password('simple'))
    print("Сложный пароль:", generate_password('complex'))
