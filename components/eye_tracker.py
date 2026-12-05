        # Status shown on the webcam preview
        if not self.face_detected:
            status = "Looking for face..."
        elif self._eyes_closed:
            status = "Eyes Closed - Gaze Unavailable"
        else:
            status = "Face Detected - Eyes Open"

        cv2.putText(
            frame,
            status,
            (10, 30),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.65,
            (0, 255, 0),
            2
        )

        # Blink count
        cv2.putText(
            frame,
            f"Blinks: {self.blink_count}",
            (10, 65),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.65,
            (255, 255, 0),
            2
        )

        # EAR
        cv2.putText(
            frame,
            f"EAR: {self.current_ear:.3f}",
            (10, 100),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.65,
            (0, 255, 255),
            2
        )

        # Calibration status
        calibration_status = (
            "Calibrated"
            if self.calibration_complete
            else "Calibration required"
        )

        cv2.putText(
            frame,
            calibration_status,
            (10, 135),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.65,
            (0, 255, 0)
            if self.calibration_complete
            else (0, 165, 255),
            2
        )

        return frame

    # --------------------------------------------------
    # SENTENCE MANAGEMENT
    # --------------------------------------------------

    def update_current_sentence(self):

        if not self.sentences:

            self.current_sentence = ""
            self.words = []

            return

        self.current_sentence_index = max(
            0,
            min(
                self.current_sentence_index,
                len(self.sentences) - 1
            )
        )

        self.current_sentence = self.sentences[
            self.current_sentence_index
        ]

        self.words = re.findall(
            r"\b\w+\b|\S",
            self.current_sentence
        )

        self.current_word_index = 0

    def add_sentences(self, sentences):

        self.sentences.extend(sentences)

        self.current_sentence_index = 0

        self.update_current_sentence()

    def get_current_sentence(self):

        return self.current_sentence

    def get_sentences(self):

        return self.sentences