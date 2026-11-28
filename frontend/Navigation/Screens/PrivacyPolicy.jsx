import React from 'react';
import { Linking, Pressable, ScrollView, StyleSheet, Text, View } from 'react-native';
import { LinearGradient } from 'expo-linear-gradient';
import { SafeAreaView } from 'react-native-safe-area-context';

// This notice describes Maya's current development implementation.
// Review the actual data practices and complete legally required disclosures
// before publishing the application to other users.
const sections = [
  {
    title: '1. About Maya',
    body: 'Maya is an AI conversational companion that answers messages and can generate images. This notice explains how the current development version handles information shared through the app.',
  },
  {
    title: '2. Information processed',
    body: 'When you chat with Maya, the app processes the messages you send, the replies Maya generates, and recent conversation history. Maya may also identify personal facts, interests, or preferences you share and save them as long-term memories for future conversations.',
  },
  {
    title: '3. How information is used',
    body: 'Your messages and recent conversation history are sent to the FastAPI backend to generate responses and understand follow-up questions. Maya retrieves relevant saved memories when they may help personalise an answer. The current application does not automatically use new conversations to retrain its AI models.',
  },
  {
    title: '4. AI models and external services',
    body: 'The current backend runs Qwen for text responses and MeinaMix Stable Diffusion for image generation. Model inference runs on the application backend rather than through a third-party hosted AI inference service. Models may originally be downloaded from Hugging Face, which is separate from sending user conversations to a hosted inference API. AI responses may sometimes be inaccurate.',
  },
  {
    title: '5. Conversation history and long-term memory',
    body: 'Recent chat messages are kept in the React Native app while its chat state is active, and a limited portion is sent with each new message. That chat state is not currently saved across app restarts. Separately, the backend can store extracted personal memories in a JSON file. Those saved memories may remain after the chat screen is closed or the app restarts.',
  },
  {
    title: '6. Generated images',
    body: 'When you request an image, the backend generates it and returns the result to the app. In the current development code, a generated image is also written to a file named test_image.png on the backend. This file may remain on the server until replaced or deleted.',
  },
  {
    title: '7. Storage and security',
    body: 'The backend processes data on the computer or server running Maya. The current development configuration uses HTTP for requests between the app and the backend, so those connections are not encrypted in transit. Avoid sharing passwords, financial credentials, or other highly sensitive information. The current implementation does not specify an automatic deletion period for stored memories.',
  },
  {
    title: '8. Your choices and privacy rights',
    body: 'You can choose what personal information to share with Maya. Depending on applicable data protection law, you may have rights to access, correct, or request deletion of your personal information, and to object to or restrict certain processing. This development version does not yet provide an in-app tool to review or delete saved memories or submit privacy requests. These capabilities and a usable privacy contact must be established before a public release.',
  },
  {
    title: '9. Changes to this notice',
    body: 'This notice describes the current development setup. If Maya’s storage, hosting, or data-handling features change, the privacy information should be updated to match those changes.',
  },
];

export default function PrivacyPolicy() {
  return (
    <LinearGradient
      colors={['#0f0c29', '#302b63', '#24243e']}
      style={styles.container}
    >
      <SafeAreaView style={styles.container} edges={['bottom']}>
        <ScrollView contentContainerStyle={styles.content}>
          <Text style={styles.title}>Privacy Policy</Text>
          <Text style={styles.subtitle}>Development version · Updated 15 November 2026</Text>

          <View style={styles.notice}>
            <Text style={styles.noticeText}>
              This notice describes the current development build of Maya. It is not a
              final public-release privacy notice.
            </Text>
          </View>

          {sections.map((section) => (
            <View key={section.title} style={styles.section}>
              <Text style={styles.heading}>{section.title}</Text>
              <Text style={styles.paragraph}>{section.body}</Text>
            </View>
          ))}

          <View style={styles.section}>
            <Text style={styles.heading}>10. More information about your rights</Text>
            <Text style={styles.paragraph}>
              In the UK, you can learn about data protection rights and how to raise a
              concern through the Information Commissioner's Office (ICO).
            </Text>
            <Pressable
              accessibilityRole="link"
              onPress={() => Linking.openURL('https://ico.org.uk/')}
              style={styles.linkWrapper}
            >
              <Text style={styles.link}>Visit ico.org.uk</Text>
            </Pressable>
          </View>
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
    paddingHorizontal: 22,
    paddingTop: 28,
    paddingBottom: 56,
  },
  title: {
    fontSize: 29,
    fontWeight: '700',
    color: '#FFFFFF',
    marginBottom: 6,
  },
  subtitle: {
    fontSize: 13,
    color: '#C8BDE7',
    marginBottom: 24,
  },
  notice: {
    borderWidth: 1,
    borderColor: '#6C5A9A',
    backgroundColor: 'rgba(255, 255, 255, 0.06)',
    borderRadius: 12,
    padding: 14,
  },
  noticeText: {
    fontSize: 14,
    lineHeight: 21,
    color: '#EEE8FA',
  },
  section: {
    marginTop: 23,
  },
  heading: {
    fontSize: 18,
    fontWeight: '600',
    color: '#E5C5FF',
    marginBottom: 9,
  },
  paragraph: {
    fontSize: 15,
    lineHeight: 24,
    color: '#F1EDF8',
  },
  linkWrapper: {
    paddingVertical: 10,
    alignSelf: 'flex-start',
  },
  link: {
    color: '#DAB9FF',
    fontSize: 15,
    fontWeight: '600',
    textDecorationLine: 'underline',
  },
});