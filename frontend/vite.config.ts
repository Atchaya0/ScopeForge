import { defineConfig } from 'vite';
import { env } from 'node:process';
const target = env.BRIEFREADY_PROXY_TARGET || 'http://127.0.0.1:8000';
export default defineConfig({server:{proxy:{'/analyse':target,'/health':target}}});
