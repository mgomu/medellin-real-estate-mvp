import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';
export default defineConfig({plugins:[react()],server:{port:5173,proxy:{'/properties':'http://localhost:8000','/transactions':'http://localhost:8000','/analytics':'http://localhost:8000','/users':'http://localhost:8000','/neighborhoods':'http://localhost:8000'}}});
