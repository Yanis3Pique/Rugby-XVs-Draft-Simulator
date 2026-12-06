import { defineConfig } from '@playwright/test';
export default defineConfig({testDir:'./tests/browser',timeout:120000,expect:{timeout:10000},workers:1,use:{baseURL:'http://127.0.0.1:5173',browserName:'chromium',channel:'msedge',headless:true},webServer:{command:'node node_modules/vite/bin/vite.js --host 127.0.0.1',url:'http://127.0.0.1:5173',reuseExistingServer:true}});
