# fix_indentation.py
with open('krystal_api.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Заменяем табы на 4 пробела
content = content.replace('\t', '    ')

with open('krystal_api.py', 'w', encoding='utf-8') as f:
    f.write(content)

print("Отступы исправлены!")