
import React from 'react';
import {
  View,
  Text,
  ScrollView,
  StyleSheet
} from 'react-native';

import { LinearGradient } from 'expo-linear-gradient';
import { SafeAreaView } from 'react-native-safe-area-context';

export default function TermsAndConditions() {

  return (
    <LinearGradient
      colors={['#0f0c29', '#302b63', '#24243e']}
      style={styles.container}
    >

      <SafeAreaView
        style={styles.container}
        edges={['bottom']}
      >

        <ScrollView contentContainerStyle={styles.content}>

          <Text style={styles.title}>
            Terms and Conditions
          </Text>

          <Text style={styles.date}>
            Last updated: 15 November 2026
          </Text>

          <Text style={styles.heading}>
            1. Introduction
          </Text>

          <Text style={styles.paragraph}>
            Welcome to Maya, an AI-powered conversational
            companion designed to provide interactive
            conversations, helpful information and
            AI-generated content.

            {'\n\n'}

            These Terms and Conditions explain the
            expectations, responsibilities and limitations
            associated with using Maya.
          </Text>

          <Text style={styles.heading}>
            2. About Maya
          </Text>

          <Text style={styles.paragraph}>
            Maya uses artificial intelligence to generate
            conversational responses and images.

            {'\n\n'}

            The application uses language models, including
            Qwen, and image-generation technology such as
            MeinaMix Stable Diffusion.

            {'\n\n'}

            Maya is an artificial intelligence system,
            not a human being. Its responses are generated
            by AI models and should not be interpreted
            as evidence of human emotions, consciousness
            or personal experiences.
          </Text>

          <Text style={styles.heading}>
            3. Responsible Use
          </Text>

          <Text style={styles.paragraph}>
            Users are expected to interact with Maya
            responsibly and lawfully.

            {'\n\n'}

            Please do not use the application to generate
            content intended to facilitate illegal activities,
            threaten or harass others, or violate the
            rights of other individuals.

            {'\n\n'}

            Users are responsible for the information
            and instructions they choose to submit
            to the application.
          </Text>

          <Text style={styles.heading}>
            4. AI-Generated Responses
          </Text>

          <Text style={styles.paragraph}>
            Maya generates responses using machine
            learning models.

            {'\n\n'}

            Although the application aims to provide
            useful and relevant information, AI-generated
            responses may sometimes be inaccurate,
            incomplete or misleading.

            {'\n\n'}

            Users should independently verify important
            information before relying on it.

            {'\n\n'}

            Maya is not a substitute for qualified medical,
            legal, financial or other professional advice.
          </Text>

          <Text style={styles.heading}>
            5. AI-Generated Images
          </Text>

          <Text style={styles.paragraph}>
            Maya provides image-generation functionality
            using artificial intelligence.

            {'\n\n'}

            Generated images may contain visual inaccuracies
            or unexpected content and may resemble
            existing creative works.

            {'\n\n'}

            Users should ensure that their use of generated
            images complies with applicable laws and
            respects the rights of others.

            {'\n\n'}

            The availability of image-generation features
            may depend on the application's technical
            configuration and available computing resources.
          </Text>

          <Text style={styles.heading}>
            6. Conversation History and Memory
          </Text>

          <Text style={styles.paragraph}>
            Maya may use recent conversation history
            and stored personal memories to maintain
            conversational context and provide
            personalised responses.

            {'\n\n'}

            Users should be mindful of the personal
            information they choose to share.

            {'\n\n'}

            Further information about how conversational
            data and memories are processed is provided
            in Maya's Privacy Policy.
          </Text>

          <Text style={styles.heading}>
            7. Application Availability
          </Text>

          <Text style={styles.paragraph}>
            Maya is currently under development.

            {'\n\n'}

            Features may change as the application
            is improved, tested and updated.

            {'\n\n'}

            The application may occasionally experience
            interruptions, technical errors or
            unavailable functionality.

            {'\n\n'}

            Continuous and uninterrupted availability
            cannot be guaranteed.
          </Text>

          <Text style={styles.heading}>
            8. User Responsibilities
          </Text>

          <Text style={styles.paragraph}>
            Users should exercise appropriate judgement
            when interacting with AI-generated content.

            {'\n\n'}

            You should avoid sharing passwords,
            financial credentials or other highly
            sensitive information through conversations.

            {'\n\n'}

            You are responsible for how you choose
            to use information and content generated
            by Maya.
          </Text>

          <Text style={styles.heading}>
            9. Limitations
          </Text>

          <Text style={styles.paragraph}>
            Maya is designed to provide AI-assisted
            conversations and content generation.

            {'\n\n'}

            AI models may occasionally misunderstand
            requests, produce unexpected results or
            generate information that does not reflect
            real-world facts.

            {'\n\n'}

            Nothing in these Terms and Conditions is
            intended to exclude or restrict rights
            that cannot lawfully be excluded under
            applicable consumer protection laws.
          </Text>

          <Text style={styles.heading}>
            10. Changes to These Terms
          </Text>

          <Text style={styles.paragraph}>
            These Terms and Conditions may be updated
            as Maya's features, functionality and
            operating requirements evolve.

            {'\n\n'}

            Users should review the Terms and Conditions
            periodically to remain informed about
            significant changes.
          </Text>

          <Text style={styles.heading}>
            11. Privacy
          </Text>

          <Text style={styles.paragraph}>
            User privacy is an important consideration
            in the development of Maya.

            {'\n\n'}

            Please refer to the Privacy Policy in the
            Settings tab for information about personal
            data processing, conversation history,
            stored memories and privacy rights.
          </Text>

        </ScrollView>

      </SafeAreaView>

    </LinearGradient>
  );
}

const styles = StyleSheet.create({

  container: {
    flex: 1,
  },

  content: {
    paddingHorizontal: 24,
    paddingTop: 30,
    paddingBottom: 60,
  },

  title: {
    fontSize: 28,
    fontWeight: 'bold',
    color: 'white',
    marginBottom: 10,
  },

  date: {
    fontSize: 13,
    color: '#C5BDE0',
    marginBottom: 30,
  },

  heading: {
    fontSize: 19,
    fontWeight: '600',
    color: '#D8B4FE',
    marginTop: 20,
    marginBottom: 10,
  },

  paragraph: {
    fontSize: 15,
    color: '#F0EDF8',
    lineHeight: 24,
    textAlign: 'left',
  },

});
