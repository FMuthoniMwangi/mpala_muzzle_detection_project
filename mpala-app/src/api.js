import axios from "axios";

const api = axios.create({
  baseURL: "http://localhost:8000",
  headers: { "Content-Type": "application/json" },
});

export const getAnimals = async () => (await api.get("/animals/")).data;

export const getImageCounts = async () =>
  (await api.get("/animals/images/counts")).data;

export const registerAnimal = async (animalData) =>
  (await api.post("/animals/", animalData)).data;

export const getAnimal = async (animalId) =>
  (await api.get(`/animals/${animalId}`)).data;

export const uploadAnimalImages = async (animalId, files) => {
  const formData = new FormData();
  files.forEach((file) => formData.append("files", file));

  const response = await api.post(
    `/animals/${animalId}/images`,
    formData,
    { headers: { "Content-Type": "multipart/form-data" } }
  );

  return response.data;
};

export const getAnimalImages = async (animalId) =>
  (await api.get(`/animals/${animalId}/images`)).data;

export default api;
