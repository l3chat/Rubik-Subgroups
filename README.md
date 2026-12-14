# Кубик Рубика 3×3×3. Спуск по подгруппам

> **Rubik-Subgroups** · Rubik’s Cube solving through subgroup chains. Group theory, Thistlethwaite’s algorithm, 3D illustrations and Python implementations.

[Читать книгу в Markdown](book.md) · [Скачать EPUB](https://raw.githubusercontent.com/l3chat/Rubik-Subgroups/main/Rubik-Subgroups.epub) · [Скачать PDF A5](https://raw.githubusercontent.com/l3chat/Rubik-Subgroups/main/Rubik-Subgroups-A5.pdf)

Как четыре этапа алгоритма Морвена Тистлетуэйта превращают сборку кубика в последовательность задач о смежных классах? Практикум на русском языке связывает теорию групп, опыты с настоящим кубиком и вычисления на Python.

В книге один пример проходит через все четыре этапа. Слева на рисунках показаны цвета, справа — метки исходных граней и ориентация рёбер. Два противоположных ракурса позволяют проверить все шесть граней.

<img src="img/F.png" width="520" alt="Один поворот F. Четыре бортовых кубика изменили ориентацию.">

## Повторить пример

[Скачай архив проекта](https://github.com/l3chat/Rubik-Subgroups/archive/refs/heads/main.zip), распакуй его и открой каталог с программами. Для решения достаточно Python 3.8 или новее.

```bash
python3 solver.py
```

Перемешивание из 18 ходов даёт решение за 6 + 8 + 9 + 10 = 33 хода в метрике HTM. Каждый спуск кратчайший. Если обратить известное перемешивание, весь кубик можно собрать за 18 ходов. Для ввода своего кубика по цветам запусти `python3 faces.py`. Порядок ввода и контрольный пример приведены в разделе 8 книги.

## Работа с книгой

Текст обеих версий находится в [book.md](book.md), девять иллюстраций — в [img](img/). Для чтения Markdown без интернета сохрани их рядом. В EPUB и PDF все рисунки уже включены.

[Автоматическая сборка PDF и EPUB](https://github.com/l3chat/Rubik-Subgroups/actions/workflows/book.yml) · [Сборка и проверка](BUILD.md) · [Соглашения проекта](CONTEXT.md)
