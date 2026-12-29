"""Write out the 462 with three extra plains. See three-join.md."""
from three_blocks import ROUNDS, HERE, build, parents, read, closed, joinable
from different_5002 import ordered, ring, text_calling, tsv


def passages(w, contacts):
    books = {}
    for line in read('two-sources.txt'):
        name, row, word = line.split()
        books[name] = list(zip(closed(row, word)[::6], word, strict=True))
    steps = list(zip(closed(ROUNDS, w, True)[::6], w, strict=True))
    i = 0
    while i < len(steps):
        best = 0
        for name, k in sorted(contacts.get(steps[i], ())):
            book = books[name]
            n = 0
            while i+n < len(steps) and steps[i+n] == book[(k+n-1) % len(book)]:
                n += 1
            if n > best:
                best, chosen, pos = n, name, k
        if best:
            yield i+1, i+best, steps[i][0], chosen, pos
            i += best
        else:
            assert steps[i][1] == 'P'
            yield i+1, i+1, steps[i][0], 'P', 0
            i += 1


def check(w, table):
    contacts = parents()
    answer, heads = [], []
    books = {k: (r, s) for k, r, s in (line.split() for line in read('two-sources.txt'))}
    for first, last, row, tag, start in table:
        assert first == 1+len(answer) and first <= last
        if tag == 'P':
            assert first == last and (row, 'P') not in contacts
            answer.append('P')
            heads.append(row)
        else:
            a, word = books[tag]
            rs = closed(a, word)[::6]
            assert rs[start-1] == row
            for z in range(last-first+1):
                i = (start-1+z) % len(word)
                answer.append(word[i])
                heads.append(rs[i])
    assert ''.join(answer) == w and heads == closed(ROUNDS, w, True)[::6]
    assert len(table) == 49 and sum(t == 'P' for _, _, _, t, _ in table) == 3


def main():
    _, _, _, w, base = build()
    contacts = parents()
    choices = joinable(base, contacts)
    assert choices['1243'] == w
    table = list(passages(w, contacts))
    check(w, table)
    print('For each cover', [(p, sum(last+1-first for first, last, _, k, _ in table
                                      if k.startswith(p))) for p in 'ABP'])
    (HERE / 'data' / 'source-passages.tsv').write_text(
        'First\tLast\tHead\tSource\tStart\n' +
        ''.join('\t'.join(map(str, row))+'\n' for row in table))
    (HERE / 'callings' / 'source-joins.txt').write_text(''.join(k+' '+v+'\n' for k, v in choices.items()))
    rows = ring(ordered(w))
    assert rows[:-1] == closed(ROUNDS, w, True)
    text = text_calling(w, rows).replace('with 393 bobs', 'with 462 bobs')
    (HERE / 'callings' / '5002-sources-462.txt').write_text(text)
    (HERE / 'data' / '5002-sources-462.tsv').write_text(tsv(w))


if __name__ == '__main__':
    main()
