# 🔨 nlp2 🔧

Tools for NLP using Python

Read UTF-8 files, clean text, split sentences and pool word vectors in Python.

<p align="center">
    <a href="https://pypi.org/project/nlp2/">
        <img alt="PyPI" src="https://img.shields.io/pypi/v/nlp2">
    </a>
    <a href="https://github.com/voidful/nlp2">
        <img alt="Download" src="https://img.shields.io/pypi/dm/nlp2">
    </a>
    <a href="https://github.com/voidful/nlp2">
        <img alt="Build" src="https://img.shields.io/github/workflow/status/voidful/nlp2/Python package">
    </a>
    <a href="https://github.com/voidful/nlp2">
        <img alt="Last Commit" src="https://img.shields.io/github/last-commit/voidful/nlp2">
    </a>
    <a href="https://www.codefactor.io/repository/github/voidful/nlp2/overview/master">
        <img src="https://www.codefactor.io/repository/github/voidful/nlp2/badge/master" alt="CodeFactor" />
    </a>
    <a href="https://codecov.io/gh/voidful/nlp2">
      <img src="https://codecov.io/gh/voidful/nlp2/branch/master/graph/badge.svg" />
    </a>
</p>

## Usage

Install:

```
pip install nlp2
```

### From text to a one-column CSV

The examples below use this checkout (`python -m pip install .`). They only
need Python's standard library. The optional `LMUtil` loads PyTorch and
Transformers on demand. Importing `nlp2` leaves the PyTorch random seed alone.

```python
from pathlib import Path
from tempfile import TemporaryDirectory
from nlp2 import read_files_into_lines, split_lines_by_punc, write_csv, read_csv

with TemporaryDirectory() as directory:
    source = Path(directory) / "input.txt"
    output = source.with_suffix(".csv")
    source.write_text("龘同學，Hello。\nMeet me at 3 pm! Walk 3.5 km.", encoding="utf-8")
    sentences = split_lines_by_punc(read_files_into_lines(source), max_len=None, separators="，。！？")
    write_csv(sentences, output)
    assert read_csv(output) == [["龘同學"], ["Hello"], ["Meet me at 3 pm"], ["Walk 3.5 km."]]
```

The separator list leaves decimal points, dates like `7/8` and hyphens intact.
It also keeps English periods. Include `.` if you want to split on every period,
including the ones in numbers. Omit `separators` for the broader default set.

The example uses a temporary directory. Choose a persistent path to keep the
CSV. `write_csv` replaces the file at that path. The reference below assumes
`from nlp2 import *` for unqualified function names.

# Features

* [File Handling](#file)
* [Text cleaning/parsing](#text)
* [Random  Utility](#random)
* [Vectorize](#vectorize)

<h2 id="file">File Handling</h2>

### get_folders_from_dir(path)

Arguments

- `path(String)` : getting all folders under this path (string)

Returns

- `path(String)(generator)` : path of folders under arguments path Examples

```
for i in get_folders_from_dir('./corpus/'):
    print(i)

'./corpus/kdd'
'./corpus/nycd'
```

### get_files_from_dir(path)

Arguments

- `path(String)` : getting all files under this path (string)

Returns

- `path(String)(generator)` : path of files under arguments path Examples

```
for i in get_files_from_dir('./data/'):
    print(i)

'./data/kdd.txt'
'./data/nycd.txt'
```

### read_dir_files_yield_lines(path)

Iterate over stripped lines of UTF-8 files directly inside a folder.
Subdirectories are skipped. Directory order depends on the filesystem.

```python
for line in read_dir_files_yield_lines("./data/"):
    print(line)
```

### read_dir_files_into_lines(path)

Return a list of lines from files directly inside a folder. Preserve surrounding
spaces and remove line endings.

```python
lines = read_dir_files_into_lines("./data/")
```

### read_files_yield_lines(path)

Iterate over a single UTF-8 file, stripping each line.

```python
for line in read_files_yield_lines("./data/kdd.txt"):
    print(line)
```

### read_files_into_lines(path)

Read a single UTF-8 file into a list. Blank lines become empty strings and
surrounding spaces are preserved.

```python
lines = read_files_into_lines("./data/kdd.txt")
```

### create_new_dir_always(dirPath)

it will replace old dir if exist,or create a new one  
Arguments

- `dirPath(String)` : dir location  
  Examples

```
create_new_dir_always('./data/')
```

### get_dir_with_notexist_create(dirPath):

it will create a new dir if not exist  
Arguments

- `dirPath(String)` : dir location that you want to make sure

Returns

- `path(String)` : dir location with surely exist Examples

```
i = get_dir_with_notexist_create('./data/kdd')
print(i)

'./data/kdd'
```

### is_file_exist(path)

Arguments

- `path(String)` : file location

Returns

- `result(Boolean)` : file exist or not,true will be exist Examples

```
i = is_file_exist('./data/kdd.txt')
print(i)

true
```

### is_dir_exist(file_dir)

Arguments

- `path(String)` : dir location

Returns

- `result(Boolean)` : dir exist or not,true will be exist Examples

```
i = is_dir_exist('./data/kdd')
print(i)

false
```

### download_file(url,save_dir)

Arguments

- `url;(String)` : download link
- `save_dir;(String)` : save location    
  Returns
- `result(string)` : file downloaded location  
  Examples

```
i = download_file('https://raw.githubusercontent.com/voidful/voidful_blog/master/assets/post_src/nninmath_3/img1','./data/')
print(i)

./data/img1
```

### read_csv(filepath, delimiter=',', *, encoding='utf-8-sig')

Return a list of rows, each containing strings. Use `read_csv_chunk` for
independent batches. A positive `chunksize` limits the row count per batch.
Both readers accept UTF-8 files with or without a byte order mark (BOM).
To keep a leading U+FEFF as part of the first field, set `encoding="utf-8"`.

```python
rows = read_csv("./data/kdd.csv")
for batch in read_csv_chunk("./data/kdd.csv", chunksize=100):
    print(len(batch))
```

Use the known delimiter when possible. For an unfamiliar file, pass
`delimiter=None` to try comma, tab, semicolon and pipe, in that order for ties.
The reader compares field counts across up to 20 records in the first 8,192
characters. It falls back to comma if it finds no multi-column candidate.
This is a guess. A single sentence containing an unquoted semicolon can look
like two fields. If you relied on implicit detection of another separator,
pass it explicitly, for example `delimiter="^"`.

### write_csv(csv_rows, loc, delimiter=None, *, encoding='utf-8')

Each string row now writes one field. To write one field per character as in
older versions, pass `list(sentence)` for that row. For multiple columns supply
a sequence of fields for each row.

```python
write_csv(["sent", "hi"], "./data/kdd.csv")
assert read_csv("./data/kdd.csv") == [["sent"], ["hi"]]
write_csv([["sent", "hi"]], "./data/pair.csv")
assert read_csv("./data/pair.csv") == [["sent", "hi"]]
```

To exchange tabular data with software that expects a UTF-8 BOM, use
`encoding="utf-8-sig"` when writing. Here a quoted first field spans two lines.

```python
from pathlib import Path
from tempfile import TemporaryDirectory
from nlp2 import read_csv, read_csv_chunk, write_csv

with TemporaryDirectory() as directory:
    source = Path(directory) / "語料.tsv"
    output = source.with_suffix(".csv")
    rows = [["初稿\n修訂版", "007"], ["含\t定位字元", "NA"]]
    write_csv(rows, source, delimiter="\t", encoding="utf-8-sig")
    batches = read_csv_chunk(source, delimiter=None, chunksize=1)
    write_csv((row for batch in batches for row in batch), output)
    assert read_csv(output) == rows
```

### read_json(filepath) and write_json(json_str, loc)

`read_json` returns a decoded Python value. Pass a Python object to
`write_json` and it returns the destination path. A pre-serialized string
is stored as a JSON string, so pass a dictionary to write an object.

```python
from pathlib import Path
from tempfile import TemporaryDirectory
from nlp2 import read_json, write_json

with TemporaryDirectory() as directory:
    path = Path(directory) / "sample.json"
    record = {"sent": '他說 "hi"', "id": "007"}
    assert write_json(record, path) == path
    assert read_json(path) == record
```

<h2 id="text">Text cleaning/parsing</h2>

### clean_httplink(string)

remove http link in context  
Arguments

- `string(String)` : a string may contain http link

Returns

- `result(String)` : string without any http link

Examples

```
y = clean_httplink("http://news.IN1802020028.htm 今天天氣http://news.we028.晴朗")
print(y)

今天天氣 晴朗
```

### clean_htmlelement(string)

remove html element in context  
Arguments

- `string(String)` : a string may contain html element

Returns

- `result(String)` : string without any html element

Examples

```
y = clean_htmlelement("<div class=""><p>Phraseg - 一言：新詞發現工具包</p></div>")
print(y)

Phraseg - 一言：新詞發現工具包
```

### clean_unused_tag(string)

remove unused tag in context  
Arguments

- `string(String)` : a string may contain unused tag

Returns

- `result(String)` : string without any unused tag

Examples

```
y = clean_unused_tag("[quote]<br>\n無聊得過此帖？！:smile_42: [/quote]<br>\n<br>\n<br>\n認同。<br>\n<br>\n改洋名，只是一個字號。")
print(y)

無聊得過此帖？！    
 
  
認同。


改洋名，只是一個字號。
```

### clean_all(string)

apply all clean method to clean context    
clean_unused_tag / clean_htmlelement / clean_httplink  
Arguments

- `string(String)` : a string may contain some garbage

Returns

- `result(String)` : clean string

Examples

```
y = clean_all("[i]234282[/i] <div class=""><p>Phraseg - 一言：新詞發現工具包http://news.IN1802020028.htm今天天氣http://news.we028.晴朗</p></div>")
print(y)

Phraseg - 一言：新詞發現工具包 今天天氣 晴朗
```

### split_lines_by_punc(lines, max_len=50, *, separators=None)

Pass a string or an iterable of strings. The splitter converts full-width
characters to half-width, strips whitespace and discards empty parts.
By default a part must contain fewer than 50 tokens according to
`split_sentence_to_array`. Set `max_len=None` to keep long sentences.

```python
y = split_lines_by_punc(["你好啊.hello，me"])
assert y == ["你好啊", "hello", "me"]
```

The default also splits on periods, slashes and hyphens. To keep decimals,
abbreviations or product codes together, pass only the characters that end
a sentence in your data. These characters are literal, with the same
half-width normalization as the input. Use `separators=""` to split only
at line breaks in a text string.

```python
from nlp2 import split_lines_by_punc

text = "李老師。U.S.A.！金額3.14元？A/B-123"
assert split_lines_by_punc(text, separators="。！？") == [
    "李老師", "U.S.A.", "金額3.14元", "A/B-123"
]
```

### split_sentence_to_ngram(sentence)

it will split sentence into n-grams as many it can

##### be careful with sentence length,long sentence will have worse performance

Arguments

- `sentence(String)` : a string with no punctuation

Returns

- `ngrams(String Array)` : ngrams array

Examples

```
split_sentence_to_ngram("加州旅館")

['加','加州',"加州旅","加州旅館","州","州旅","州旅館","旅","旅館","館"]
```

### split_sentence_to_ngram_in_part(sentence)

it will split sentence into n-grams with diff start point as many it can

##### be careful with sentence length,long sentence will have worse performance

Arguments

- `sentence(String)` : a string with no punctuation

Returns

- `ngrams(Array)` : 2D array with diff start in ngram

Examples

```
split_sentence_to_ngram_in_part("加州旅館")

[['加','加州',"加州旅","加州旅館"],["州","州旅","州旅館"],["旅","旅館"],["館"]]
```

### split_text_in_all_ways(sentence)

it will try to find all possible segments way to split sentence  
Arguments

- `sentence(String)` : input sentence

Returns

- `seg list(String Array)` : all segments in a array

Examples

```
split_text_in_all_ways("加州旅館")

['加 州 旅 館', '加 州 旅館', '加 州旅 館', '加 州旅館', '加州 旅館', '加州旅 館', '加州旅館']
```

### split_sentence_to_array(sentence,merge_non_eng=False)

use to split sentences in different kind of language Arguments

- `sentence(String)` : input sentence
- `merge_non_eng(boolean,optional)` : split non english in char or not

Returns

- `segment array(String Array)` : word array

```
split_sentence_to_array('你好 are  u 可以',merge_non_eng = True)

['你好', 'are', 'u', '可以']

split_sentence_to_array('你好 are  u 可以')

['你', '好', 'are', 'u', '可', '以']
```

### join_words_to_sentence(words_array):

Arguments

- `words_array(String Array)` : input array

Returns

- `sentence(String)` : output sentence Examples

```
join_words_to_sentence(['你好', 'are', "可以"])

你好are可以
```

### passage_into_chunk(passage, chunk_size):

split a passage in particular size  
if part of a sentence excite chunk size, it still put hole sentence into it  
Arguments

- `passage(String)` : input passage
- `num_of_paragraphs(int)` : num of character in one chunk

Returns

- `chunk array(String Array)` : passage in chunk size Examples

```
passage_into_chunk("xxxxxxxx\noo\nyyzz\ngggggg\nkkkk\n",10)

['xxxxxxxx\noo\n', 'yyzz\ngggggg\n']
```

### is_all_english(text)

Arguments

- `text(String)` : input text Returns
- `result(Boolean)` : whether the text is all English or not Examples

```
is_all_english("1SGD")
is_all_english("1SG哦")

True
False
```

### is_contain_number(text)

Arguments

- `text(String)` : input text

Returns

- `result(Boolean)` : whether the text contain number or not Examples

```
is_contain_number("1SGD")
is_contain_number("SG哦")

True
False
```

### is_contain_english(text)

Arguments

- `text(String)` : input text  
  Returns
- `result(Boolean)` : whether the text contain english or not Examples

```
is_contain_english("1SGD")
is_contain_english("123哦")

True
False
```

### is_list_contain_string(text)

Arguments

- `str(String)` : input text
- `list(String list)` : input string    
  Returns
- `result(Boolean)` : whether the text is a part of list item  
  Examples

```
is_list_contain_string("a", ['a', 'dcd'])
is_list_contain_string("a", ['abcd', 'dcd'])
is_list_contain_string("a", ['bdc', 'dcd'])

True
True
False
```

### full2half(text)

Arguments

- `string(String)` : input string which needs turn to half

Returns

- `(String)` : a half-string

Examples

```
full2half("，,")

,,
```

### half2full(text)

Convert printable ASCII characters to full width, including spaces (U+3000).
Other characters, including ŀ (U+0140), are preserved.

Arguments

- `text(String)` : input string which needs turn to full

Returns

- `(String)` : a full-string Examples

```
half2full("，,")

，，
```

<h2 id="vectorize">Vectorize</h2>

Vectorize implemented following paper ：  
Baseline Needs More Love:On Simple Word-Embedding-Based Models and Associated Pooling Mechanisms

Use a mapping from tokens to same-size vectors or a keyed embedding model.
Unknown keys are skipped. An empty or entirely unknown document produces
zeros. Check existing indexes and recompute stored vectors when upgrading.
Earlier releases pooled across the wrong axis and truncated the result of
`doc2vec_concat`. It now returns exactly twice the embedding size.

```python
import nlp2

vectors = {"你": [2, 0, 5], "好": [0, -2, 3], "啊": [6, -4, 1]}
assert nlp2.doc2vec_aver(vectors, 3, "你好") == [1, -1, 4]
assert nlp2.doc2vec_max(vectors, 3, "你好") == [2, 0, 5]
assert nlp2.doc2vec_concat(vectors, 3, "你好") == [1, -1, 4, 2, 0, 5]
assert nlp2.doc2vec_hier(vectors, 3, "你好啊", windows=2) == [3, -1, 4]
```

### doc2vec_aver(pretrained_emb, emb_size, context)

Mean over known tokens in each dimension.

### doc2vec_max(pretrained_emb, emb_size, context)

Maximum over known tokens in each dimension.

### doc2vec_concat(pretrained_emb, emb_size, context)

Mean vector followed by the maximum vector.

### doc2vec_hier(pretrained_emb, emb_size, context, windows)

Average tokens within each sliding window and take the maximum across
window vectors. Windows with no known token are ignored.

### cosine_similarity(vector1, vector2)

Supply vectors of equal length. A zero norm yields zero similarity.

```python
assert cosine_similarity([1, 0], [0, 1]) == 0
```

<h2 id="random">Random Utility</h2>

### random_string(length)

Arguments

- `length(int)` : length with random string

Returns

- `randstr(String)` : size will be length in "0123456789ABCDEF"
  Examples

```
random_string(10)

D6857CE0F4
```

### random_string_with_timestamp(length)

Arguments

- `length(int)` : length with random string

Returns

- `randstr(String)` : size will be length + timestamp length(10)
  Examples

```
random_string_with_timestamp(1)

1435474326D
```

### random_value_in_array_form(array)

random value with range in array form  
int,float : [min,max]  
string : [candidate1,candidate2...]

Arguments

- `range(array)` : range in array form

Returns

- `random result(depend on input)` : a random value under input condition Examples

```
# for string
y = random_value_in_array_form(["SGD","ADAM","XDA"])
print(y)

'ADAM'

# for int
y = random_value_in_array_form([1,12])
print(y)

4

# for float
y = random_value_in_array_form([0.01,1.00])
print(y)

0.34
```
