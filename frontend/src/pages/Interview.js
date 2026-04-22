import { useEffect, useRef, useState } from "react";
import "../styles/Interview.css";

export default function Interview() {
  const videoRef = useRef(null);
  const mediaRecorderRef = useRef(null);
  const recognitionRef = useRef(null);

  const [stream, setStream] = useState(null);
  const [recording, setRecording] = useState(false);
  const [currentQuestion, setCurrentQuestion] = useState("");
  const [answerText, setAnswerText] = useState("");
  const [conversationHistory, setConversationHistory] = useState([]);
  const [isLoading, setIsLoading] = useState(true);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [questionCount, setQuestionCount] = useState(0);
  const [analysisResults, setAnalysisResults] = useState([]);

  // Fetch first question
  useEffect(() => {
    const startInterview = async () => {
      try {
        const field = localStorage.getItem("field");
        const user = JSON.parse(localStorage.getItem("user"));
        const res = await fetch("http://localhost:5000/api/first-question", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ field, user_id: user?.id }),
        });
        const data = await res.json();
        setCurrentQuestion(data.question);
      } catch (err) {
        console.error(err);
        setCurrentQuestion("Tell me about your background and key projects.");
      } finally {
        setIsLoading(false);
      }
    };
    startInterview();
  }, []);

  // Camera setup
  useEffect(() => {
    let stream;
    const startCamera = async () => {
      try {
        stream = await navigator.mediaDevices.getUserMedia({ video: true, audio: true });
        if (videoRef.current) {
          videoRef.current.srcObject = stream;
          videoRef.current.onloadedmetadata = () => videoRef.current.play();
        }
        setStream(stream);
      } catch (err) {
        console.error("Camera error:", err);
      }
    };
    startCamera();
    return () => {
      if (stream) stream.getTracks().forEach(track => track.stop());
    };
  }, []);

  // Speech recognition
  useEffect(() => {
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (SpeechRecognition) {
      recognitionRef.current = new SpeechRecognition();
      recognitionRef.current.continuous = true;
      recognitionRef.current.interimResults = true;
      recognitionRef.current.lang = "en-US";
      recognitionRef.current.onresult = (event) => {
        let transcript = "";
        for (let i = event.resultIndex; i < event.results.length; i++) {
          transcript += event.results[i][0].transcript;
        }
        setAnswerText(transcript);
      };
    }
  }, []);

  const speakQuestion = () => {
    if (!currentQuestion) return;
    const utterance = new SpeechSynthesisUtterance(currentQuestion);
    utterance.lang = "en-US";
    utterance.rate = 1;
    speechSynthesis.speak(utterance);
  };

  const startAnswer = () => {
    if (!stream) return;
    const mimeType = MediaRecorder.isTypeSupported('video/webm') ? 'video/webm' : 'video/mp4';
    const recorder = new MediaRecorder(stream, { mimeType });
    mediaRecorderRef.current = recorder;

    const chunks = [];
    recorder.ondataavailable = (e) => {
      if (e.data.size > 0) chunks.push(e.data);
    };

    recorder.onstop = async () => {
      const blob = new Blob(chunks, { type: mimeType });
      await uploadAndProcess(blob);
    };

    recorder.start(1000); // Collect data in 1-second chunks
    setRecording(true);
    recognitionRef.current?.start();
  };

  const uploadVideo = async (blob) => {
    const formData = new FormData();
    formData.append("video", blob, `interview_${Date.now()}.webm`);
    const res = await fetch("http://localhost:5000/api/upload-video", {
      method: "POST",
      body: formData,
    });
    const data = await res.json();
    return data.video_path;
  };

  const uploadAndProcess = async (blob) => {
    setIsSubmitting(true);
    const answer = answerText;
    if (!answer.trim()) {
      alert("Please speak an answer.");
      setIsSubmitting(false);
      return;
    }

    const newHistory = [...conversationHistory, { question: currentQuestion, answer }];
    setConversationHistory(newHistory);

    const videoPath = await uploadVideo(blob);
    const user = JSON.parse(localStorage.getItem("user"));
    const payload = {
      text: answer,
      video_path: videoPath,
      user_id: user?.id,
      question: currentQuestion,
    };

    // ✅ Use native fetch instead of Axios
    const response = await fetch("http://localhost:5000/api/analyze", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    const analysisData = await response.json();

    setAnalysisResults(prev => [...prev, analysisData]);
    const newQuestionCount = questionCount + 1;
    setQuestionCount(newQuestionCount);

    if (newQuestionCount >= 3) {
      const allResults = [...analysisResults, analysisData];
      const finalScore = computeAverage(allResults, 'score');
      const finalVoice = computeAverage(allResults, 'voice');
      const finalFace = computeAverage(allResults, 'face');
      const finalAnswer = computeAverage(allResults, 'answer');
      const finalConfidence = computeAverage(allResults, 'confidence');
      const finalEmotion = mode(allResults.map(r => r.emotion));

      const feedbackPayload = {
        conversation_history: newHistory,
        scores: {
          voice: finalVoice,
          face: finalFace,
          answer: finalAnswer,
          score: finalScore,
          confidence: finalConfidence,
          emotion: finalEmotion,
        },
        field: localStorage.getItem("field"),
      };

      let aiFeedback = "";
      try {
        const feedbackRes = await fetch("http://localhost:5000/api/ai-feedback", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(feedbackPayload),
        });
        const feedbackData = await feedbackRes.json();
        aiFeedback = feedbackData.feedback;
      } catch (err) {
        console.error("AI feedback failed:", err);
        aiFeedback = "Your interview is complete. Review your scores above to identify areas for improvement.";
      }

      const finalResult = {
        score: finalScore,
        voice: finalVoice,
        face: finalFace,
        emotion: finalEmotion,
        answer: finalAnswer,
        confidence: finalConfidence,
        feedback: aiFeedback,
      };
      localStorage.setItem("result", JSON.stringify(finalResult));
      window.location.href = "/result";
      return;
    }

    const field = localStorage.getItem("field");
    const res = await fetch("http://localhost:5000/api/next-question", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        user_id: user?.id,
        field,
        previous_question: currentQuestion,
        previous_answer: answer,
        history: newHistory,
      }),
    });
    const data = await res.json();
    setCurrentQuestion(data.question);
    setAnswerText("");
    setIsSubmitting(false);
    setTimeout(() => speakQuestion(), 500);
  };

  const stopAnswer = () => {
    if (!recording) return;
    mediaRecorderRef.current?.stop();
    recognitionRef.current?.stop();
    setRecording(false);
  };

  const computeAverage = (arr, field) => {
    if (!arr.length) return 0;
    const sum = arr.reduce((acc, cur) => acc + (cur[field] || 0), 0);
    return Math.round(sum / arr.length);
  };

  const mode = (arr) => {
    const freq = {};
    arr.forEach(item => { freq[item] = (freq[item] || 0) + 1; });
    let maxCount = 0, maxItem = null;
    for (const [item, count] of Object.entries(freq)) {
      if (count > maxCount) { maxCount = count; maxItem = item; }
    }
    return maxItem || "neutral";
  };

  if (isLoading) return <div className="interview-body"><h2>Loading interview questions...</h2></div>;

  return (
    <div className="interview-body">
      <div className="video-box">
        <video ref={videoRef} autoPlay muted playsInline />
      </div>
      <div className="question-box">
        <h2>AI Interviewer</h2>
        <div className="question">{currentQuestion}</div>
        <button onClick={speakQuestion}>🔊 Replay Question</button>
        <div className="controls">
          {!recording ? (
            <button onClick={startAnswer} disabled={isSubmitting}>🎤 Start Speaking</button>
          ) : (
            <button onClick={stopAnswer}>⏹ Stop & Upload</button>
          )}
        </div>
        <textarea value={answerText} readOnly placeholder="Your spoken answer will appear here..." />
        <p>Questions answered: {questionCount} / 3</p>
      </div>
    </div>
  );
}