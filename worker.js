// Fait tourner l'IA dans un fil séparé pour que la page reste fluide.
import { WebWorkerMLCEngineHandler } from './web-llm-0.2.79.js';

const handler = new WebWorkerMLCEngineHandler();
self.onmessage = (msg) => { handler.onmessage(msg); };
