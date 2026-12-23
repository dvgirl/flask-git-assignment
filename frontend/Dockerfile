FROM node:20-alpine

WORKDIR /app
ENV NODE_ENV=production
RUN chown node:node /app
USER node
COPY --chown=node:node package*.json ./
RUN npm ci --omit=dev
COPY --chown=node:node server.js ./
COPY --chown=node:node public ./public

EXPOSE 3000
CMD ["node", "server.js"]
