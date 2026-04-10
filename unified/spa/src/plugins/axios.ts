import axios, { type AxiosInstance } from "axios";

const baseURL:string = import.meta.env.VITE_API_URL;
console.log('baseURL', baseURL);
const api: AxiosInstance = axios.create({
  baseURL: baseURL,
  headers: {
    "Content-Type": "application/json",
  },
  timeout: 10000,
});

export default api;