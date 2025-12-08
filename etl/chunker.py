from typing import List, Dict, Any, Tuple
from langchain_text_splitters import RecursiveCharacterTextSplitter
import re

ROMAN_NUMERALS = {
    'I': 1, 'II': 2, 'III': 3, 'IV': 4, 'V': 5, 'VI': 6,
    'VII': 7, 'VIII': 8, 'IX': 9, 'X': 10, 'XI': 11, 'XII': 12
}

WORD_NUMBERS = {
    'One': 1, 'Two': 2, 'Three': 3, 'Four': 4, 'Five': 5,
    'Six': 6, 'Seven': 7, 'Eight': 8, 'Nine': 9, 'Ten': 10,
    'Eleven': 11, 'Twelve': 12
}

def find_structure_markers(text: str) -> Tuple[List[Dict], List[Dict]]:
    lines = text.split('\n')
    
    books = []
    chapters = []
    
    book_pattern = re.compile(r'^\s*BOOK\s+(I|II|III|IV|V|VI)\s*$')
    chapter_pattern = re.compile(r'^\s*Chapter\s+([0-9]+|One|Two|Three|Four|Five|Six|Seven|Eight|Nine|Ten|Eleven|Twelve):\s*$')
    
    char_pos = 0
    for line_num, line in enumerate(lines):
        line_stripped = line.strip()
        
        book_match = book_pattern.search(line_stripped)
        if book_match and len(line_stripped) < 50:
            book_num = book_match.group(1).upper()
            books.append({
                'book': f'Book {book_num}',
                'book_roman': book_num,
                'position': char_pos,
                'line_num': line_num
            })
        
        chapter_match = chapter_pattern.match(line_stripped)
        if chapter_match and len(line_stripped) < 100:
            chapter_num = chapter_match.group(1)
            
            if chapter_num.isdigit():
                chapter_arabic = int(chapter_num)
            elif chapter_num in WORD_NUMBERS:
                chapter_arabic = WORD_NUMBERS[chapter_num]
            else:
                char_pos += len(line) + 1
                continue
            
            if chapter_arabic > 20:
                char_pos += len(line) + 1
                continue
            
            chapters.append({
                'chapter': f'Chapter {chapter_arabic}',
                'position': char_pos,
                'line_num': line_num
            })
        
        char_pos += len(line) + 1
    
    return books, chapters

def get_metadata_for_position(position: int, books: List[Dict], chapters: List[Dict]) -> Tuple[str, str, str]:
    current_book = "Book I"
    current_volume = "Fellowship"
    current_chapter = "Prologue"
    
    for book in books:
        if position >= book['position']:
            current_book = book['book']
            book_num = book['book_roman']
            
            if book_num in ["I", "II"]:
                current_volume = "Fellowship"
            elif book_num in ["III", "IV"]:
                current_volume = "Two Towers"
            elif book_num in ["V", "VI"]:
                current_volume = "Return of the King"
    
    for chapter in chapters:
        if position >= chapter['position']:
            current_chapter = chapter['chapter']
    
    return current_volume, current_book, current_chapter

def chunk_text(text: str, chunk_size: int = 800, chunk_overlap: int = 150) -> List[Dict[str, Any]]:
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=["\n\n\n", "\n\n", "\n", ". ", " ", ""]
    )
    
    books, chapters = find_structure_markers(text)
    
    print(f"Found {len(books)} books and {len(chapters)} chapters in the text")
    
    chunks = []
    raw_chunks = splitter.create_documents([text])
    
    text_position = 0
    for i, doc in enumerate(raw_chunks):
        content = doc.page_content
        
        volume, book, chapter = get_metadata_for_position(text_position, books, chapters)
        
        chunks.append({
            "content": content,
            "metadata": {
                "volume": volume,
                "book": book,
                "chapter": chapter,
                "position": i,
                "source": "lotr_trilogy_pdf"
            }
        })
        
        text_position += chunk_size - chunk_overlap
        
    return chunks
