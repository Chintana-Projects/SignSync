const API =
    "https://signsync-backend-7m43.onrender.com";

export async function startCertification() {

    const response =
        await fetch(
            `${API}/certification/start`,
            {
                method: "POST"
            }
        );

    return await response.json();

}