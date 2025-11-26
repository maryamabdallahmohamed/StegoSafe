echo "Super Secret Text" > secret.txt
uv run encrypt.py --in secret.txt  --out encrypted.bin --key mykey.key 
uv run embed.py --image /Users/maryamsaad/Downloads/IMG_9350.png  --data encrypted.bin  --out stego.png
uv run extract.py --image stego.png --out retrieved.bin
uv run decrypt.py --in retrieved.bin --out revealed.txt --key mykey.key
cat revealed.txt