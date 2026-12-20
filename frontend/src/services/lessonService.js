
import api from "./api";

export const getLessons = async () => {
    const response = await api.get("/lessons/");
    return response.data;
};

export const createLesson = async (lesson) => {
    const response = await api.post("/lessons/", lesson);
    return response.data;
};

export const updateLesson = async (id, lesson) => {
    const response = await api.put(
        `/lessons/${id}`,
        null,
        {
            params: {
                title: lesson.title,
                description: lesson.description,
                category: lesson.category
            }
        }
    );

    return response.data;
};

export const updateLessonStatus = async (id, isActive) => {
    const response = await api.patch(
        `/lessons/${id}/status`,
        null,
        {
            params: {
                is_active: isActive
            }
        }
    );

    return response.data;
};
