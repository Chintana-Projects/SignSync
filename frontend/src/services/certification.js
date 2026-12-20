import api from "./api";

export async function startCertification() {
    const response = await api.post("/certification/start");
    return response.data;
}