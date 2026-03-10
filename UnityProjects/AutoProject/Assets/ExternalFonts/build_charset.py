import sys

def main():
    if len(sys.argv) < 3:
        print("Usage: python3 build_charset.py input.txt output.txt")
        return
        
    input_file = sys.argv[1]
    output_file = sys.argv[2]
    
    with open(input_file, 'r', encoding='utf-8') as f:
        content = f.read()
        
    unique_chars = sorted(list(set([c for c in content if not c.isspace()])))
    print(f"Loaded {len(unique_chars)} unique characters.")
    
    with open(output_file, 'w', encoding='utf-8') as f:
        for c in unique_chars:
            hex_val = hex(ord(c))
            f.write(f"{hex_val}\n")
            
    print(f"Wrote msdf-atlas-gen charset to {output_file}")

if __name__ == '__main__':
    main()
