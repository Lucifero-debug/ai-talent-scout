import { useState, useEffect, useRef } from 'react';

export const useSpeech = () => {
  const [isListening, setIsListening] = useState(false);
  const [transcript, setTranscript] = useState('');
  
  const recognitionRef = useRef(null);
  const silenceTimerRef = useRef(null);

  useEffect(() => {
    if (typeof window !== 'undefined') {
      const SpeechRecognition = (window ).SpeechRecognition || (window ).webkitSpeechRecognition;
      
      if (SpeechRecognition) {
        recognitionRef.current = new SpeechRecognition();
        recognitionRef.current.continuous = true; // We control the stop
        recognitionRef.current.interimResults = true; 
        recognitionRef.current.lang = 'en-US';

        recognitionRef.current.onresult = (event) => {
          let fullTranscript = '';
          for (let i = event.resultIndex; i < event.results.length; i++) {
             fullTranscript += event.results[i][0].transcript;
          }
          
          setTranscript(fullTranscript);

          if (silenceTimerRef.current) clearTimeout(silenceTimerRef.current);

          silenceTimerRef.current = setTimeout(() => {
            stopListening(); 
          }, 2000); 
        };

        recognitionRef.current.onend = () => {
          setIsListening(false);
          // Safety cleanup
          if (silenceTimerRef.current) clearTimeout(silenceTimerRef.current);
        };
      }
    }
    
    // Cleanup on unmount
    return () => {
        if (recognitionRef.current) recognitionRef.current.stop();
    }
  }, []);

  const startListening = () => {
    if (recognitionRef.current) {
      setTranscript('');
      setIsListening(true);
      try {
        recognitionRef.current.start();
      } catch(e) {
        console.warn("Recognition already started");
      }
    }
  };

  const stopListening = () => {
    // FORCE STOP: Don't check 'isListening' state here (avoids closure bugs)
    if (recognitionRef.current) {
      recognitionRef.current.stop();
      setIsListening(false);
      if (silenceTimerRef.current) clearTimeout(silenceTimerRef.current);
    }
  };

  const toggleListening = () => {
    if (isListening) {
      stopListening();
    } else {
      startListening();
    }
  };

  const speak = (text) => {
    if ('speechSynthesis' in window) {
        window.speechSynthesis.cancel();
        const utterance = new SpeechSynthesisUtterance(text);
        const voices = window.speechSynthesis.getVoices();
        const preferredVoice = voices.find(v => v.name.includes("Google US English")) || voices[0];
        utterance.voice = preferredVoice;
        window.speechSynthesis.speak(utterance);
    }
  };

  return { isListening, transcript, startListening, stopListening, toggleListening, speak };
};