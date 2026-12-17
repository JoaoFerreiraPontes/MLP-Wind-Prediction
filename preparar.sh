#!/usr/bin/env bash
# Ajusta os caminhos dos scripts para a pasta onde o pacote foi descompactado (rodar uma vez).
# Os scripts foram escritos no ambiente original com as raízes /home/claude/tcc e /home/claude/rev; a árvore tcc/ e rev/
# deste pacote reproduz essa estrutura, de modo que basta trocar as duas raízes.
set -e
RAIZ=$(cd "$(dirname "$0")" && pwd)
if [ -f "$RAIZ/.preparado" ]; then echo "Já preparado para $(cat "$RAIZ/.preparado")."; exit 0; fi
grep -rlE "/home/claude/(tcc|rev)" "$RAIZ/tcc" "$RAIZ/rev" --include=*.py | while read -r f; do
  sed -i "s#/home/claude/tcc#$RAIZ/tcc#g; s#/home/claude/rev#$RAIZ/rev#g" "$f"; done
echo "$RAIZ" > "$RAIZ/.preparado"
n=$(grep -rlE "/home/claude/" "$RAIZ/tcc" "$RAIZ/rev" --include=*.py | wc -l)
echo "Caminhos ajustados para $RAIZ (restantes com /home/claude: $n)."
