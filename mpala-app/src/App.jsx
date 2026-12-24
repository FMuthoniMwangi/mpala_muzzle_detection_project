
import { useState, useRef, useEffect } from "react";
import { getAnimals, getImageCounts, getAnimalImages, registerAnimal as saveAnimal, uploadAnimalImages } from "./api";
import HealthRecords from "./HealthRecords";
import Transfers from "./Transfers";
import Notifications from "./Notifications";
import Settings from "./Settings";

import {
  LayoutDashboard,
  ScanFace,
  Beef,
  HeartPulse,
  ArrowLeftRight,
  Bell,
  Plus,
  Activity,
  ChevronRight,
  Search,
  Menu,
  X,
  ClipboardList,
  Settings as SettingsIcon,
  UploadCloud,
  Image as ImageIcon,
  Trash2,
  CheckCircle2,
  UserPlus,
  Eye,
} from "lucide-react";

import "./index.css";

const navigation = [
  { name: "Dashboard", icon: LayoutDashboard },
  { name: "Identify Cattle", icon: ScanFace },
  { name: "Animal Registry", icon: Beef },
  { name: "Health Records", icon: HeartPulse },
  { name: "Transfers", icon: ArrowLeftRight },
  { name: "Notifications", icon: Bell },
];

function App() {
  const [activePage, setActivePage] = useState("Dashboard");
  const [search, setSearch] = useState("");
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const [selectedImage, setSelectedImage] = useState(null);
  const [imageError, setImageError] = useState("");
  const [identifying, setIdentifying] = useState(false);
  const [identificationResult, setIdentificationResult] = useState(null);
  const [reviewing, setReviewing] = useState(false);
  const [reviewMessage, setReviewMessage] = useState("");
  const [reviewError, setReviewError] = useState("");
  const [cattle, setCattle] = useState([]);
  const [loadingCattle, setLoadingCattle] = useState(true);
  const [apiError, setApiError] = useState("");

  useEffect(() => {
    let active = true;

    Promise.all([getAnimals(), getImageCounts()])
      .then(([data, imageCounts]) => {
        if (!active) return;
        const records = Array.isArray(data) ? data : [];

        setCattle(records.map((animal) => ({
          id: String(animal.animal_id),
          sex: animal.sex?.toLowerCase() === "male" ? "Male" :
               animal.sex?.toLowerCase() === "female" ? "Female" : "?",
          age: animal.date_of_birth || "?",
          images: Number(imageCounts?.[String(animal.animal_id)] || 0),
          notes: animal.notes || "",
        })));
      })
      .catch((error) => {
        if (active) {
          setApiError(
            error.response?.data?.detail ||
            "Could not load animal records and image counts: " + error.message
          );
        }
      })
      .finally(() => {
        if (active) setLoadingCattle(false);
      });

    return () => { active = false; };
  }, []);
  const [showRegistration, setShowRegistration] = useState(false);
  const [newId, setNewId] = useState("");
  const [newAge, setNewAge] = useState("");
  const [newPhotos, setNewPhotos] = useState([]);
  const [registrationError, setRegistrationError] = useState("");
  const [selectedAnimal, setSelectedAnimal] = useState(null);
  const [animalImages, setAnimalImages] = useState([]);
  const [loadingAnimalImages, setLoadingAnimalImages] = useState(false);
  const [animalImagesError, setAnimalImagesError] = useState("");
  const [previewAnimalImage, setPreviewAnimalImage] = useState(null);
  const [additionalPhotos, setAdditionalPhotos] = useState([]);
  const [uploadingAdditionalPhotos, setUploadingAdditionalPhotos] = useState(false);
  const [additionalPhotosError, setAdditionalPhotosError] = useState("");
  const [additionalPhotosMessage, setAdditionalPhotosMessage] = useState("");
  const additionalPhotosInputRef = useRef(null);



  useEffect(() => {
    if (!selectedAnimal) {
      setAnimalImages([]);
      return;
    }

    let active = true;
    setLoadingAnimalImages(true);
    setAnimalImagesError("");
    setAnimalImages([]);

    getAnimalImages(selectedAnimal.id)
      .then((data) => {
        if (active) setAnimalImages(Array.isArray(data) ? data : []);
      })
      .catch((error) => {
        if (active) {
          setAnimalImagesError(
            error.response?.data?.detail || error.message ||
            "Could not load this animal's photographs."
          );
        }
      })
      .finally(() => {
        if (active) setLoadingAnimalImages(false);
      });

    return () => { active = false; };
  }, [selectedAnimal?.id]);

  const fileInputRef = useRef(null);
  const registrationInputRef = useRef(null);

  const navigate = (page) => {
    setActivePage(page);
    setSidebarOpen(false);
    setSelectedAnimal(null);
  };

  const filteredCattle = cattle.filter((animal) =>
    animal.id.toLowerCase().includes(search.toLowerCase())
  );

  const handleImage = (file) => {
    setImageError("");
    setSelectedImage(null);

    if (!file) return;

    if (!["image/jpeg", "image/png"].includes(file.type)) {
      setImageError("Please upload a JPG or PNG image.");
      return;
    }

    if (file.size > 10 * 1024 * 1024) {
      setImageError("Image must be smaller than 10 MB.");
      return;
    }

    setSelectedImage({
      file,
      preview: URL.createObjectURL(file),
    });
  };

  const removeImage = () => {
    if (selectedImage?.preview) {
      URL.revokeObjectURL(selectedImage.preview);
    }

    setSelectedImage(null);
    setImageError("");

    if (fileInputRef.current) {
      fileInputRef.current.value = "";
    }
  };

  const submitVerification = async (decision, animalId = null) => {
    if (!identificationResult?.log_id || reviewing) return;

    setReviewing(true);
    setReviewMessage("");
    setReviewError("");

    try {
      const response = await fetch(
        `http://localhost:8000/identify/${identificationResult.log_id}/review`,
        {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            decision,
            animal_id: animalId
          })
        }
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Could not save verification.");
      }

      setIdentificationResult((previous) => ({
        ...previous,
        decision,
        confirmed_animal_id: animalId
      }));

      setReviewMessage(data.message || "Verification saved successfully.");
    } catch (error) {
      setReviewError(error.message);
    } finally {
      setReviewing(false);
    }
  };
  const identifyAnimal = async () => {
    if (!selectedImage || identifying) return;

    setIdentifying(true);
    setImageError("");
    setIdentificationResult(null);

    try {
      const formData = new FormData();
      formData.append("file", selectedImage.file);

      const response = await fetch("http://localhost:8000/identify/", {
        method: "POST",
        body: formData
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Identification failed.");
      }

      const candidatesWithImages = await Promise.all(
        (data.candidates || []).map(async (candidate) => {
          const url = `http://localhost:8000/animals/${encodeURIComponent(candidate.animal_id)}/images`;

          try {
            const imageResponse = await fetch(url);

            if (!imageResponse.ok) {
              console.error("Image request failed:", candidate.animal_id, imageResponse.status);
              return { ...candidate, images: [], imageError: `HTTP ${imageResponse.status}` };
            }

            const imageData = await imageResponse.json();
            const images = Array.isArray(imageData) ? imageData : imageData.value || [];

            console.log("Images loaded:", candidate.animal_id, images.length);

            return { ...candidate, images };
          } catch (error) {
            console.error("Image fetch error:", candidate.animal_id, error);
            return { ...candidate, images: [], imageError: error.message };
          }
        })
      );

      setIdentificationResult({
        ...data,
        candidates: candidatesWithImages
      });
    } catch (error) {
      setImageError(
        error.message || "Could not connect to the identification service."
      );
    } finally {
      setIdentifying(false);
    }
  };
  const handleRegistrationPhotos = (files) => {
    setRegistrationError("");

    const incoming = Array.from(files || []);

    const valid = incoming.filter(
      (file) =>
        ["image/jpeg", "image/png"].includes(file.type) &&
        file.size <= 10 * 1024 * 1024
    );

    if (valid.length !== incoming.length) {
      setRegistrationError(
        "Only JPG and PNG images up to 10 MB each are accepted."
      );
    }

    setNewPhotos((previous) => [...previous, ...valid].slice(0, 20));
  };

  const removeRegistrationPhoto = (index) => {
    setNewPhotos((previous) =>
      previous.filter((_, i) => i !== index)
    );
  };

  const handleAdditionalPhotoSelection = (files) => {
    setAdditionalPhotosError("");
    setAdditionalPhotosMessage("");

    const incoming = Array.from(files || []);
    const valid = incoming.filter(
      (file) =>
        ["image/jpeg", "image/png"].includes(file.type) &&
        file.size <= 10 * 1024 * 1024
    );

    if (valid.length !== incoming.length) {
      setAdditionalPhotosError("Only JPG and PNG images up to 10 MB each are accepted.");
    }

    if (additionalPhotos.length + valid.length > 20) {
      setAdditionalPhotosError("A maximum of 20 photographs can be uploaded at once.");
      return;
    }

    setAdditionalPhotos((previous) => [...previous, ...valid]);
  };

  const uploadAdditionalAnimalPhotos = async () => {
    if (!selectedAnimal || additionalPhotos.length === 0) return;

    setUploadingAdditionalPhotos(true);
    setAdditionalPhotosError("");
    setAdditionalPhotosMessage("");

    try {
      await uploadAnimalImages(selectedAnimal.id, additionalPhotos);

      const [images, counts] = await Promise.all([
        getAnimalImages(selectedAnimal.id),
        getImageCounts()
      ]);

      setAnimalImages(Array.isArray(images) ? images : []);

      const updatedCount = Number(counts?.[String(selectedAnimal.id)] || 0);

      setCattle((previous) =>
        previous.map((animal) =>
          animal.id === selectedAnimal.id
            ? { ...animal, images: updatedCount }
            : animal
        )
      );

      setSelectedAnimal((previous) =>
        previous ? { ...previous, images: updatedCount } : previous
      );

      setAdditionalPhotos([]);
      setAdditionalPhotosMessage("Photographs uploaded successfully.");

      if (additionalPhotosInputRef.current) {
        additionalPhotosInputRef.current.value = "";
      }
    } catch (error) {
      setAdditionalPhotosError(
        error.response?.data?.detail || error.message ||
        "Could not upload the photographs."
      );
    } finally {
      setUploadingAdditionalPhotos(false);
    }
  };
  const registerAnimal = async (event) => {
    event.preventDefault();
    setRegistrationError("");

    const id = newId.trim().toUpperCase().replace(/\s+/g, "");

    if (!/^(?:\d{1,4}|[A-Z]{1,3}\d{1,4})$/.test(id)) {
      setRegistrationError("Enter a valid ID, e.g. 066 or M118.");
      return;
    }

    if (cattle.some((animal) => animal.id === id)) {
      setRegistrationError("This animal ID is already registered.");
      return;
    }

    if (newPhotos.length < 3) {
      setRegistrationError("Please upload at least 3 muzzle photographs.");
      return;
    }

    const sex = /^\d{1,4}$/.test(id) ? "male" : "female";
    const notes = newAge.trim() ? "Age: " + newAge.trim() : "";

    try {
      const savedAnimal = await saveAnimal({
        animal_id: id,
        sex,
        notes,
      });

      let uploadedCount = 0;
      let uploadWarning = "";

      try {
        const result = await uploadAnimalImages(id, newPhotos);
        uploadedCount = result.images?.length ?? 0;
      } catch (uploadError) {
        uploadWarning =
          "Animal registered, but photo upload failed: " +
          (uploadError.response?.data?.detail || uploadError.message);
      }

      const animal = {
        id: String(savedAnimal.animal_id),
        sex: savedAnimal.sex === "male" ? "Male" : "Female",
        age: newAge.trim() || "—",
        images: uploadedCount,
        notes: savedAnimal.notes || "",
      };

      setCattle((previous) => [animal, ...previous]);
      setNewId("");
      setNewAge("");
      setNewPhotos([]);
      setShowRegistration(false);
      setSearch("");
      setSelectedAnimal(animal);
      setRegistrationError(uploadWarning);
    } catch (error) {
      setRegistrationError(
        error.response?.data?.detail ||
        "Could not register animal. Check that the backend is running."
      );
    }
  };

  const renderDashboard = () => (
    <>
      <section className="welcome-banner">
        <div>
          <p className="eyebrow">
            MPALA LIVESTOCK MANAGEMENT
          </p>
          <h1>Welcome back.</h1>
          <p>
            Manage your livestock and monitor your farm from one place.
          </p>
        </div>

        <div className="welcome-icon">
          <Beef size={58} strokeWidth={1.2} />
        </div>
      </section>

      <section className="stats-grid">
        <div className="stat-card">
          <div className="stat-icon"><Beef /></div>
          <p>Total Cattle</p>
          <h2>{cattle.length}</h2>
          <span>Records in database</span>
        </div>

        <div className="stat-card">
          <div className="stat-icon"><ScanFace /></div>
          <p>Muzzle Images</p>
          <h2>4,431</h2>
          <span>Usable research images</span>
        </div>

        <div className="stat-card">
          <div className="stat-icon"><Activity /></div>
          <p>Male Cattle</p>
          <h2>â€”</h2>
          <span>Awaiting complete registry data</span>
        </div>

        <div className="stat-card">
          <div className="stat-icon"><HeartPulse /></div>
          <p>Female Cattle</p>
          <h2>â€”</h2>
          <span>Awaiting complete registry data</span>
        </div>
      </section>

      <section className="content-grid">
        <div className="panel cattle-panel">
          <div className="panel-heading">
            <div>
              <h2>Animal Registry</h2>
              <p>Recently listed cattle records</p>
            </div>

            <button
              className="text-button"
              onClick={() => navigate("Animal Registry")}
            >
              View all <ChevronRight size={16} />
            </button>
          </div>

          <div className="table-search">
            <Search size={17} />
            <input
              placeholder="Search animal ID..."
              value={search}
              onChange={(e) => setSearch(e.target.value)}
            />
          </div>

          <div className="table-wrapper">
            <table>
              <thead>
                <tr>
                  <th>Animal ID</th>
                  <th>Sex</th>
                  <th>Age</th>
                  <th>Muzzle images</th>
                </tr>
              </thead>

              <tbody>
                {filteredCattle.slice(0, 5).map((animal) => (
                  <tr key={animal.id}>
                    <td><strong>{animal.id}</strong></td>
                    <td>
                      <span className={`sex ${animal.sex.toLowerCase()}`}>
                        {animal.sex}
                      </span>
                    </td>
                    <td>{animal.age}</td>
                    <td>{animal.images}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          <p className="demo-note">
            Research and registered cattle records loaded from the database.
          </p>
        </div>

        <div className="panel actions-panel">
          <div className="panel-heading">
            <div>
              <h2>Quick Actions</h2>
              <p>Common farm activities</p>
            </div>
          </div>

          {[
            {
              icon: ScanFace,
              title: "Identify cattle",
              description: "Scan a muzzle to identify an animal",
              page: "Identify Cattle",
            },
            {
              icon: Plus,
              title: "Register an animal",
              description: "Add a new animal to the registry",
              page: "Animal Registry",
            },
            {
              icon: HeartPulse,
              title: "Add health record",
              description: "Record treatment or vaccination",
              page: "Health Records",
            },
            {
              icon: ArrowLeftRight,
              title: "Ownership transfer",
              description: "Manage an animal ownership change",
              page: "Transfers",
            },
          ].map((item) => {
            const Icon = item.icon;

            return (
              <button
                className="action-item"
                key={item.title}
                onClick={() => navigate(item.page)}
              >
                <span className="action-icon">
                  <Icon />
                </span>

                <span>
                  <strong>{item.title}</strong>
                  <small>{item.description}</small>
                </span>

                <ChevronRight size={17} />
              </button>
            );
          })}
        </div>
      </section>
    </>
  );

  const renderIdentify = () => (
    <div className="identify-page">
      <div className="identify-intro">
        <div className="identify-heading-icon">
          <ScanFace size={25} />
        </div>

        <div>
          <h2>Cattle Identification</h2>
          <p>
            Upload a clear photograph of a cow's muzzle for
            biometric identification.
          </p>
        </div>
      </div>

      <div className="panel upload-panel">
        <div className="panel-heading">
          <div>
            <h2>Upload muzzle image</h2>
            <p>Choose a photograph from your device.</p>
          </div>
          <span className="upload-step">STEP 01</span>
        </div>

        {!selectedImage ? (
          <div
            className="upload-dropzone"
            onClick={() => fileInputRef.current?.click()}
            onDragOver={(e) => e.preventDefault()}
            onDrop={(e) => {
              e.preventDefault();
              handleImage(e.dataTransfer.files[0]);
            }}
            role="button"
            tabIndex={0}
          >
            <div className="upload-icon">
              <UploadCloud size={32} />
            </div>

            <h3>Drag and drop your image here</h3>
            <p>or click to browse files</p>

            <span className="upload-format">
              Supported formats: JPG, JPEG and PNG Â· Maximum 10 MB
            </span>

            <button
              className="primary-button"
              type="button"
              onClick={(e) => {
                e.stopPropagation();
                fileInputRef.current?.click();
              }}
            >
              <ImageIcon size={17} /> Choose image
            </button>
          </div>
        ) : (
          <div className="selected-image-container">
            <div className="selected-image-preview">
              <img
                src={selectedImage.preview}
                alt="Selected cattle muzzle"
              />
            </div>

            <div className="selected-image-details">
              <span className="image-ready">
                <CheckCircle2 size={16} /> Image selected
              </span>

              <h3>{selectedImage.file.name}</h3>

              <p>
                {(selectedImage.file.size / (1024 * 1024)).toFixed(2)} MB
              </p>

              <button
                className="remove-image-button"
                onClick={removeImage}
              >
                <Trash2 size={16} /> Remove image
              </button>
            </div>
          </div>
        )}

        {imageError && (
          <p className="upload-error">{imageError}</p>
        )}

        <input
          ref={fileInputRef}
          type="file"
          accept="image/jpeg,image/png"
          hidden
          onChange={(e) => handleImage(e.target.files[0])}
        />
        {identificationResult && (
          <div className="panel identification-result">
            <h2>Identification result</h2>
            <p>Status: <strong>{identificationResult.status}</strong></p>

            {identificationResult.best_candidate?.animal_id && (
              <p>
                Animal ID: <strong>{identificationResult.best_candidate.animal_id}</strong>
              </p>
            )}

            {identificationResult.best_candidate && (
              <p>
                Matching distance: {identificationResult.best_candidate.distance.toFixed(4)}
              </p>
            )}

            <p>
              Detection confidence: {(identificationResult.detection_confidence * 100).toFixed(1)}%
            </p>

            <p>{identificationResult.message}</p>

            {reviewMessage && <p className="success-message">{reviewMessage}</p>}
            {reviewError && <p className="upload-error">{reviewError}</p>}

            {identificationResult.needs_review && (
              <p className="upload-error">
                Manual verification required before confirming this animal.
              </p>
            )}

            {identificationResult.candidates?.length > 0 && (
              <div className="candidate-comparison">
                <h3>Compare possible matches</h3>
                <p>Review the registered muzzle images before confirming an identity.</p>

                {identificationResult.candidates.map((candidate) => (
                  <div className="candidate-card" key={candidate.animal_id}>
                    <div className="candidate-heading">
                      <h4>Animal {candidate.animal_id}</h4>
                      <span>Distance: {candidate.distance.toFixed(4)}</span>
                    </div>

                    {candidate.images?.length > 0 ? (
                      <div className="candidate-image-grid">
                        {candidate.images.slice(0, 6).map((image) => (
                          <img
                            key={image.id}
                            src={`http://localhost:8000${image.url}`}
                            alt={`Registered muzzle for animal ${candidate.animal_id}`}
                            loading="lazy"
                          />
                        ))}
                      </div>
                    ) : (
                      <p>No registered images available.</p>
                    )}

                    {candidate.images?.length > 6 && (
                      <p>{candidate.images.length - 6} more registered images available.</p>
                    )}

                    <button
                      className="primary-button"
                      onClick={() => submitVerification("confirmed_match", candidate.animal_id)}
                      disabled={reviewing || identificationResult.decision}
                    >
                      Confirm this animal
                    </button>
                  </div>
                ))}

                <button
                  className="secondary-button"
                  onClick={() => submitVerification("no_match")}
                  disabled={reviewing || identificationResult.decision}
                >
                  None of these animals
                </button>
              </div>
            )}
          </div>
        )}

        <div className="upload-guidance">
          <h3>For the best identification results</h3>
          <ul>
            <li>Capture the muzzle from the front where possible.</li>
            <li>Ensure the muzzle is clearly visible and in focus.</li>
            <li>Avoid shadows, obstructions and excessive blur.</li>
            <li>Use a well-lit photograph with sufficient detail.</li>
          </ul>
        </div>

        <div className="identify-actions">
          <button
            className="secondary-button"
            onClick={removeImage}
            disabled={!selectedImage || identifying}
          >
            Clear image
          </button>

          <button
            className="primary-button"
            disabled={!selectedImage || identifying}
            onClick={identifyAnimal}
          >
            <ScanFace size={17} /> {identifying ? "Identifying..." : "Identify animal"}
          </button>
        </div>
      </div>

      <div className="identification-note">
        <Activity size={19} />
        <p>
          <strong>How it works:</strong> MPALA detects the muzzle,
          processes the image and compares its biometric embedding
          against registered cattle profiles. The trained model
          will be connected in a later stage.
        </p>
      </div>
    </div>
  );

  const renderRegistry = () => (
    <div className="registry-page">
      <div className="registry-heading">
        <div>
          <h2>Animal Registry</h2>
          <p>
            Manage animal profiles and their identification records.
          </p>
        </div>

        <button
          className="primary-button"
          onClick={() => {
            setShowRegistration(true);
            setSelectedAnimal(null);
          }}
        >
          <Plus size={17} /> Register animal
        </button>
      </div>

      {selectedAnimal && (
        <section className="panel animal-gallery-panel">
          <div className="panel-heading">
            <div>
              <h2>Animal profile: {selectedAnimal.id}</h2>
              <p>
                {selectedAnimal.sex} ? {selectedAnimal.images} muzzle photographs
              </p>
            </div>
            <button
              className="icon-button"
              onClick={() => setSelectedAnimal(null)}
              aria-label="Close animal profile"
            >
              <X size={19} />
            </button>
          </div>

          <div className="additional-photo-upload">
            <input
              ref={additionalPhotosInputRef}
              type="file"
              accept="image/jpeg,image/png"
              multiple
              hidden
              onChange={(e) => handleAdditionalPhotoSelection(e.target.files)}
            />

            <button
              type="button"
              className="secondary-button"
              onClick={() => additionalPhotosInputRef.current?.click()}
              disabled={uploadingAdditionalPhotos}
            >
              <UploadCloud size={16} /> Add photographs
            </button>

            {additionalPhotos.length > 0 && (
              <div className="photo-list">
                {additionalPhotos.map((photo, index) => (
                  <div className="photo-list-item" key={`${photo.name}-${index}`}>
                    <ImageIcon size={17} />
                    <span>{photo.name}</span>
                    <button
                      type="button"
                      onClick={() =>
                        setAdditionalPhotos((previous) =>
                          previous.filter((_, i) => i !== index)
                        )
                      }
                      aria-label="Remove photograph"
                    >
                      <X size={16} />
                    </button>
                  </div>
                ))}

                <button
                  className="secondary-button"
                  onClick={() => submitVerification("no_match")}
                  disabled={reviewing || identificationResult.decision}
                >
                  None of these animals
                </button>
              </div>
            )}

            {additionalPhotosError && (
              <p className="upload-error">{additionalPhotosError}</p>
            )}

            {additionalPhotosMessage && (
              <p className="success-message">{additionalPhotosMessage}</p>
            )}

            <button
              type="button"
              className="primary-button"
              onClick={uploadAdditionalAnimalPhotos}
              disabled={uploadingAdditionalPhotos || additionalPhotos.length === 0}
            >
              {uploadingAdditionalPhotos ? "Uploading..." : "Upload photographs"}
            </button>
          </div>
          {loadingAnimalImages && <p>Loading muzzle photographs...</p>}

          {animalImagesError && (
            <p className="upload-error">{animalImagesError}</p>
          )}

          {!loadingAnimalImages && !animalImagesError && animalImages.length === 0 && (
            <p>No photographs are stored for this animal yet.</p>
          )}

          {animalImages.length > 0 && (
            <div className="animal-photo-grid">
              {animalImages.map((photo) => (
                <button
                  type="button"
                  className="animal-photo-card"
                  key={photo.id}
                  onClick={() => setPreviewAnimalImage(photo)}
                >
                  <img
                    src={`http://localhost:8000${photo.url}`}
                    alt={`Muzzle photograph of animal ${selectedAnimal.id}`}
                    loading="lazy"
                  />
                  <span>{photo.filename}</span>
                </button>
              ))}
            </div>
          )}
        </section>
      )}

      {previewAnimalImage && (
        <div
          className="animal-photo-modal"
          onClick={() => setPreviewAnimalImage(null)}
        >
          <button
            type="button"
            className="animal-photo-modal-close"
            onClick={() => setPreviewAnimalImage(null)}
            aria-label="Close image preview"
          >
            <X size={24} />
          </button>
          <img
            src={`http://localhost:8000${previewAnimalImage.url}`}
            alt="Enlarged muzzle photograph"
            onClick={(e) => e.stopPropagation()}
          />
        </div>
      )}

      {showRegistration && (
        <form
          className="panel registration-panel"
          onSubmit={registerAnimal}
        >
          <div className="panel-heading">
            <div>
              <h2>Register a new animal</h2>
              <p>
                Enter the animal ID and upload its muzzle photographs.
              </p>
            </div>

            <button
              type="button"
              className="icon-button"
              onClick={() => {
                setShowRegistration(false);
                setRegistrationError("");
              }}
            >
              <X size={19} />
            </button>
          </div>

          <div className="registration-fields">
            <label>
              Animal ID <span>*</span>
              <input
                value={newId}
                onChange={(e) => setNewId(e.target.value)}
                placeholder="e.g. 066 or M118"
                maxLength={20}
              />
            </label>

            <label>
              Age <small>(optional)</small>
              <input
                value={newAge}
                onChange={(e) => setNewAge(e.target.value)}
                placeholder="e.g. 3 years"
              />
            </label>
          </div>

          <div className="id-convention">
            <strong>Animal ID convention</strong>
            <p>
              Numeric-only IDs are classified as male.
              Letter-and-number IDs are classified as female.
              IDs are stored as text to preserve leading zeros.
            </p>
          </div>

          <div className="registration-upload">
            <div>
              <h3>Muzzle photographs</h3>
              <p>
                Upload at least 3 clear JPG or PNG images.
                Maximum 10 MB per image.
              </p>
            </div>

            <button
              type="button"
              className="secondary-button"
              onClick={() => registrationInputRef.current?.click()}
            >
              <UploadCloud size={16} /> Add photos
            </button>

            <input
              ref={registrationInputRef}
              type="file"
              accept="image/jpeg,image/png"
              multiple
              hidden
              onChange={(e) =>
                handleRegistrationPhotos(e.target.files)
              }
            />
          </div>

          {newPhotos.length > 0 && (
            <div className="photo-list">
              {newPhotos.map((photo, index) => (
                <div
                  className="photo-list-item"
                  key={`${photo.name}-${index}`}
                >
                  <ImageIcon size={17} />
                  <span>{photo.name}</span>

                  <button
                    type="button"
                    onClick={() => removeRegistrationPhoto(index)}
                    aria-label="Remove photo"
                  >
                    <X size={16} />
                  </button>
                </div>
              ))}
            </div>
          )}

          <p className="photo-count">
            {newPhotos.length} of at least 3 required photos added.
          </p>

          {registrationError && (
            <p className="upload-error">{registrationError}</p>
          )}

          <div className="registration-actions">
            <button
              type="button"
              className="secondary-button"
              onClick={() => {
                setShowRegistration(false);
                setNewPhotos([]);
                setRegistrationError("");
              }}
            >
              Cancel
            </button>

            <button type="submit" className="primary-button">
              <UserPlus size={17} /> Save animal
            </button>
          </div>
        </form>
      )}

      <div className="registry-stats">
        <div className="registry-stat">
          <span>Total records</span>
          <strong>{cattle.length}</strong>
        </div>

        <div className="registry-stat">
          <span>Male</span>
          <strong>
            {cattle.filter((a) => a.sex === "Male").length}
          </strong>
        </div>

        <div className="registry-stat">
          <span>Female</span>
          <strong>
            {cattle.filter((a) => a.sex === "Female").length}
          </strong>
        </div>
      </div>

      <div className="panel registry-table-panel">
        <div className="panel-heading">
          <div>
            <h2>Registered animals</h2>
            <p>
              {loadingCattle ? "Loading records..." : cattle.length + " records loaded from database"}
            </p>
          </div>

          <div className="table-search">
            <Search size={17} />
            <input
              placeholder="Search by animal ID..."
              value={search}
              onChange={(e) => setSearch(e.target.value)}
            />
          </div>
        </div>

        <div className="table-wrapper">
          <table>
            <thead>
              <tr>
                <th>Animal ID</th>
                <th>Sex</th>
                <th>Age</th>
                <th>Muzzle images</th>
                <th>Profile</th>
              </tr>
            </thead>

            <tbody>
              {filteredCattle.map((animal) => (
                <tr key={animal.id}>
                  <td><strong>{animal.id}</strong></td>

                  <td>
                    <span className={`sex ${animal.sex.toLowerCase()}`}>
                      {animal.sex}
                    </span>
                  </td>

                  <td>{animal.age}</td>
                  <td>{animal.images}</td>

                  <td>
                    <button
                      type="button"
                      className="view-button"
                      onClick={(e) => {
                        e.stopPropagation();
                        setSelectedAnimal(animal);
                      }}
                    >
                      View
                    </button>
                  </td>
                </tr>
              ))}

              {filteredCattle.length === 0 && (
                <tr>
                  <td colSpan="5">
                    No matching animal records.
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>

        <p className="demo-note">
          Animal records and muzzle photographs are stored in the MPALA database.
        </p>
      </div>
    </div>
  );

  const renderPlaceholder = () => {
    const pages = {
      "Health Records": {
        icon: HeartPulse,
        description: "Keep track of animal health, treatments and vaccinations.",
        detail: "Record health events and maintain a history of vaccinations, treatments and veterinary visits.",
      },
      Transfers: {
        icon: ArrowLeftRight,
        description: "Manage changes in animal ownership.",
        detail: "Ownership changes will require verification and acceptance before the animal's ownership record is updated.",
      },
      Notifications: {
        icon: Bell,
        description: "Stay informed about important farm activities.",
        detail: "Reminders and alerts will appear here once the notification system is connected.",
      },
      Settings: {
        icon: SettingsIcon,
        description: "Manage your MPALA account and preferences.",
        detail: "Account settings will be available here.",
      },
    };

    const page = pages[activePage] || pages["Health Records"];
    const Icon = page.icon;

    return (
      <section className="panel page-placeholder">
        <div className="page-placeholder-icon">
          <Icon size={32} />
        </div>

        <h2>{activePage}</h2>
        <p className="page-description">{page.description}</p>

        <div className="page-information">
          <ClipboardList size={20} />
          <p>{page.detail}</p>
        </div>

        <p className="coming-soon">
          This section is ready for implementation.
        </p>
      </section>
    );
  };

  const renderPage = () => {
    if (activePage === "Dashboard") return renderDashboard();
    if (activePage === "Identify Cattle") return renderIdentify();
    if (activePage === "Animal Registry") return renderRegistry();
    if (activePage === "Health Records") return <HealthRecords />;
    if (activePage === "Transfers") return <Transfers />;
    if (activePage === "Notifications") return <Notifications />;
    if (activePage === "Settings") return <Settings />;

    return renderPlaceholder();
  };

  return (
    <div className="app-layout">
      {sidebarOpen && (
        <div
          className="mobile-overlay"
          onClick={() => setSidebarOpen(false)}
        />
      )}

      <aside className={`sidebar ${sidebarOpen ? "sidebar-open" : ""}`}>
        <div className="brand">
          <div className="brand-mark">
            <Beef size={25} />
          </div>

          <div>
            <h2>MPALA</h2>
            <span>LIVESTOCK SYSTEM</span>
          </div>

          <button
            className="close-sidebar"
            onClick={() => setSidebarOpen(false)}
          >
            <X size={20} />
          </button>
        </div>

        <div className="sidebar-label">MENU</div>

        <nav className="sidebar-nav">
          {navigation.map((item) => {
            const Icon = item.icon;

            return (
              <button
                key={item.name}
                className={`nav-item ${
                  activePage === item.name ? "active" : ""
                }`}
                onClick={() => navigate(item.name)}
              >
                <Icon size={19} />
                <span>{item.name}</span>
              </button>
            );
          })}
        </nav>

        <div className="sidebar-bottom">
          <button
            className={`nav-item ${
              activePage === "Settings" ? "active" : ""
            }`}
            onClick={() => navigate("Settings")}
          >
            <SettingsIcon size={19} />
            <span>Settings</span>
          </button>

          <div className="sidebar-footer">
            <div className="profile-avatar">M</div>
            <div>
              <strong>Farm Manager</strong>
              <span>Administrator</span>
            </div>
          </div>
        </div>
      </aside>

      <main className="main-content">
        <header className="topbar">
          <div className="topbar-left">
            <button
              className="menu-toggle"
              onClick={() => setSidebarOpen(true)}
            >
              <Menu size={22} />
            </button>

            <div>
              <p className="breadcrumb">
                Pages / {activePage}
              </p>
              <h2>{activePage}</h2>
            </div>
          </div>

          <button
            className="notification-button"
            onClick={() => navigate("Notifications")}
          >
            <Bell size={20} />
          </button>
        </header>

        <div className="page-content">
          {renderPage()}
        </div>

        <footer className="app-footer">
          <span>MPALA Â© 2026</span>
          <span>
            Muzzle Pattern Analysis & Livestock Authentication
          </span>
        </footer>
      </main>
    </div>
  );
}

export default App;
















