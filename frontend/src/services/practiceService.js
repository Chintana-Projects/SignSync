
import api from "./api";

export async function getStudentProgress(studentId) {
    try {
        const response = await api.get(
            `/dashboard/progress/${studentId}`
        );

        return response.data;

    } catch (error) {
        console.error("Progress API Error:", error);
        return null;
    }
}

export async function getRecommendations(studentId) {
    try {
        const response = await api.get(
            `/recommendations/${studentId}`
        );

        return response.data;

    } catch (error) {
        console.error("Recommendation API Error:", error);
        return null;
    }
}
