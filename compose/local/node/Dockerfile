FROM node:23-alpine

# Define o diretório de trabalho
WORKDIR /app

# Copia os arquivos de dependência para aproveitar o cache (caso exista package.json)
COPY package*.json .

# Instala o Tailwind CSS e seu CLI
RUN npm install tailwindcss @tailwindcss/cli

# Copia todo o código da aplicação
COPY . .

# Copia o script de start para o diretório adequado e garante permissão de execução
COPY ./compose/local/node/start /start
RUN chmod +x /start

# Define o comando de entrada padrão (pode ser sobrescrito no docker-compose)
CMD ["/start"]
